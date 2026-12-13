//! Tiempo de uso de MoonOS: el contador que corre en segundo plano.
//!
//! Hace lo mismo que `moonos-tiempo --vigilar` (Python), pero gasta mucho menos memoria y procesador, porque está
//! prendido todo el día. La ventana «Tiempo de uso» sigue en Python y lee los mismos archivos:
//!
//!   ~/.local/share/moonos/tiempo/apps.json   las apps que la persona eligió ({"apps": [...], "pausado": false})
//!   ~/.local/share/moonos/tiempo/uso.json    los segundos de cada app por día ({"<id>": {"2026-12-13": 3600.0}})
//!
//! Cada CADA segundos (15) mira qué apps elegidas están abiertas y les suma el rato; no cuenta con la pantalla
//! bloqueada ni con el contador en pausa. Guarda cada minuto (y al cerrarse). Solo uno cuenta a la vez (candado
//! en «.vigilando»). Nada sale del PC.
//! Pruebas: MOONOS_TIEMPO_DIR cambia la carpeta de datos y MOONOS_TIEMPO_CADA los segundos entre revisiones.

use regex::Regex;
use serde_json::{Map, Value};
use std::collections::{HashMap, HashSet};
use std::fs::{self, File, OpenOptions};
use std::os::unix::fs::MetadataExt;
use std::os::unix::io::AsRawFd;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::{Duration, Instant};

/// En uso.json: el tiempo con al menos una app abierta (sin sumar dos veces).
const TOTAL: &str = "_alguna";

static SALIR: AtomicBool = AtomicBool::new(false);

extern "C" fn al_cerrar(_: libc::c_int) {
    SALIR.store(true, Ordering::SeqCst);
}

// ---------------------------------------------------------------- datos

fn carpeta() -> PathBuf {
    match std::env::var_os("MOONOS_TIEMPO_DIR") {
        Some(d) if !d.is_empty() => PathBuf::from(d),
        _ => PathBuf::from(std::env::var_os("HOME").unwrap_or_default()).join(".local/share/moonos/tiempo"),
    }
}

fn leer_json(ruta: &Path) -> Value {
    fs::read_to_string(ruta).ok().and_then(|t| serde_json::from_str(&t).ok()).unwrap_or(Value::Null)
}

fn escribir_json(dir: &Path, ruta: &Path, datos: &Value) -> std::io::Result<()> {
    fs::create_dir_all(dir)?;
    let mut tmp = ruta.as_os_str().to_owned();
    tmp.push(".tmp");
    fs::write(&tmp, serde_json::to_string_pretty(datos).unwrap_or_default())?;
    fs::rename(&tmp, ruta)
}

/// Una app elegida, como la guarda la ventana en apps.json.
#[derive(Debug, Default, Clone)]
struct App {
    id: String,
    steam: String,
    desktop: String,
    exes: Vec<String>,
    archivo: String,
}

fn texto(v: &Value) -> String {
    match v {
        Value::String(s) => s.clone(),
        Value::Number(n) => n.to_string(),
        _ => String::new(),
    }
}

fn config(dir: &Path) -> (Vec<App>, bool) {
    let c = leer_json(&dir.join("apps.json"));
    let pausado = c.get("pausado").and_then(Value::as_bool).unwrap_or(false);
    let apps = c
        .get("apps")
        .and_then(Value::as_array)
        .map(|lista| {
            lista
                .iter()
                .filter_map(|a| {
                    let id = texto(a.get("id")?);
                    if id.is_empty() {
                        return None;
                    }
                    Some(App {
                        id,
                        steam: a.get("steam").map(texto).unwrap_or_default(),
                        desktop: a.get("desktop").map(texto).unwrap_or_default(),
                        exes: a
                            .get("exes")
                            .and_then(Value::as_array)
                            .map(|e| e.iter().map(texto).filter(|s| !s.is_empty()).collect())
                            .unwrap_or_default(),
                        archivo: a.get("archivo").map(texto).unwrap_or_default(),
                    })
                })
                .collect()
        })
        .unwrap_or_default();
    (apps, pausado)
}

// ---------------------------------------------------------------- procesos

#[derive(Debug, Default)]
struct Proceso {
    pid: u32,
    argv: Vec<String>,
    exe: String,
    cgroup: String,
}

/// Cómo escribe systemd un nombre en las unidades (cgroups): «-» pasa a «\x2d».
fn unidad(nombre: &str) -> String {
    nombre
        .chars()
        .map(|c| if c.is_alphanumeric() || ":_.".contains(c) { c.to_string() } else { format!("\\x{:02x}", c as u32) })
        .collect()
}

/// Plasma abre cada app en su propia unidad de systemd: «app-<id>@….service» o «app-<id>-….scope»
/// (Flatpak: «app-flatpak-<id>-….scope»). Así se reconoce la app y todo lo que ella abre.
fn patron_unidad(desktop: &str) -> Regex {
    let mut ids: Vec<String> = vec![regex::escape(desktop), regex::escape(&unidad(desktop))];
    ids.dedup();
    Regex::new(&format!(r"(?m)/app-(?:[^/@]*?-)?(?:{})(?:@[^/]*\.service|-[^/-]*\.scope)$", ids.join("|")))
        .expect("patrón de unidad")
}

fn procesos() -> Vec<Proceso> {
    let mio = unsafe { libc::getuid() };
    let yo = std::process::id();
    let mut lista = Vec::new();
    let Ok(dir) = fs::read_dir("/proc") else { return lista };
    for e in dir.flatten() {
        let nombre = e.file_name();
        let Some(pid) = nombre.to_str().and_then(|s| s.parse::<u32>().ok()) else { continue };
        if pid == yo {
            continue;
        }
        let base = e.path();
        match fs::metadata(&base) {
            Ok(m) if m.uid() == mio => {}
            _ => continue,
        }
        let Ok(crudo) = fs::read(base.join("cmdline")) else { continue };
        let argv: Vec<String> =
            crudo.split(|b| *b == 0).filter(|a| !a.is_empty()).map(|a| String::from_utf8_lossy(a).into_owned()).collect();
        if argv.is_empty() {
            continue; // hilos del kernel
        }
        let exe = fs::read_link(base.join("exe"))
            .map(|p| p.to_string_lossy().trim_end_matches(" (deleted)").to_string())
            .unwrap_or_default();
        let Ok(cgroup) = fs::read(base.join("cgroup")) else { continue };
        lista.push(Proceso { pid, argv, exe, cgroup: String::from_utf8_lossy(&cgroup).into_owned() });
    }
    lista
}

fn appimage_de(pid: u32) -> Option<String> {
    let datos = fs::read(format!("/proc/{pid}/environ")).ok()?;
    datos.split(|b| *b == 0).find_map(|x| x.strip_prefix(b"APPIMAGE=").map(|v| String::from_utf8_lossy(v).into_owned()))
}

fn nombre_base(ruta: &str) -> &str {
    ruta.rsplit('/').next().unwrap_or(ruta)
}

struct Reconocedor {
    interpretes: Regex,
    unidades: HashMap<String, Regex>,
}

impl Reconocedor {
    fn new() -> Self {
        Reconocedor {
            interpretes: Regex::new(r"^(python[0-9.]*|bash|sh|dash|zsh|perl|ruby|node|java|mono|wine(64)?(-preloader)?)$")
                .expect("intérpretes"),
            unidades: HashMap::new(),
        }
    }

    fn coincide(&mut self, app: &App, p: &Proceso) -> bool {
        if !app.steam.is_empty() {
            // Steam lanza cada juego con «reaper … AppId=N»
            let buscado = format!("AppId={}", app.steam);
            return p.argv.iter().any(|a| *a == buscado);
        }
        if !app.desktop.is_empty() {
            let patron = self.unidades.entry(app.desktop.clone()).or_insert_with(|| patron_unidad(&app.desktop));
            if patron.is_match(&p.cgroup) {
                return true; // abierta desde el menú, el dock o KRunner
            }
        }
        if app.exes.is_empty() {
            return false;
        }
        let primero = if p.exe.is_empty() { &p.argv[0] } else { &p.exe };
        let mut candidatos: Vec<&str> = vec![&p.exe, &p.argv[0]];
        if self.interpretes.is_match(nombre_base(primero)) && p.argv.len() > 1 {
            candidatos.push(&p.argv[1]);
        }
        for c in candidatos.into_iter().filter(|c| !c.is_empty()) {
            if app.exes.iter().any(|e| e == c || e == nombre_base(c)) {
                return true;
            }
        }
        if app.archivo.to_lowercase().ends_with(".appimage") && p.exe.contains("/.mount_") {
            return appimage_de(p.pid).as_deref() == Some(app.archivo.as_str()); // lo que corre adentro de un AppImage
        }
        false
    }

    fn abiertas(&mut self, apps: &[App], lista: &[Proceso]) -> HashSet<String> {
        apps.iter().filter(|a| lista.iter().any(|p| self.coincide(a, p))).map(|a| a.id.clone()).collect()
    }
}

fn pantalla_bloqueada() -> bool {
    let Some(sesion) = std::env::var_os("XDG_SESSION_ID").filter(|s| !s.is_empty()) else { return false };
    let Ok(mut hijo) = Command::new("loginctl")
        .arg("show-session")
        .arg(sesion)
        .args(["-p", "LockedHint", "--value"])
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .spawn()
    else {
        return false;
    };
    let inicio = Instant::now();
    loop {
        match hijo.try_wait() {
            Ok(Some(_)) => break,
            Ok(None) if inicio.elapsed() < Duration::from_secs(3) => std::thread::sleep(Duration::from_millis(50)),
            _ => {
                let _ = hijo.kill();
                let _ = hijo.wait();
                return false;
            }
        }
    }
    let mut salida = String::new();
    if let Some(mut s) = hijo.stdout.take() {
        let _ = std::io::Read::read_to_string(&mut s, &mut salida);
    }
    salida.trim() == "yes"
}

// ---------------------------------------------------------------- en segundo plano

/// Segundos sin guardar: {id: {día: s}}.
type Pendiente = HashMap<String, HashMap<String, f64>>;

fn guardar(dir: &Path, pendiente: &mut Pendiente) {
    if pendiente.is_empty() {
        return;
    }
    let ruta = dir.join("uso.json");
    // se lee de nuevo: la ventana pudo borrar algo
    let mut uso = match leer_json(&ruta) {
        Value::Object(m) => m,
        _ => Map::new(),
    };
    for (app_id, dias) in pendiente.iter() {
        let entrada = uso.entry(app_id.clone()).or_insert_with(|| Value::Object(Map::new()));
        if !entrada.is_object() {
            *entrada = Value::Object(Map::new());
        }
        let m = entrada.as_object_mut().expect("objeto");
        for (dia, s) in dias {
            let antes = m.get(dia).and_then(Value::as_f64).unwrap_or(0.0);
            let nuevo = ((antes + s) * 10.0).round() / 10.0;
            m.insert(dia.clone(), serde_json::Number::from_f64(nuevo).map(Value::Number).unwrap_or(Value::Null));
        }
    }
    if escribir_json(dir, &ruta, &Value::Object(uso)).is_ok() {
        pendiente.clear();
    }
}

fn vigilar() -> i32 {
    let dir = carpeta();
    if fs::create_dir_all(&dir).is_err() {
        return 1;
    }
    let candado: File = match OpenOptions::new().create(true).write(true).truncate(true).open(dir.join(".vigilando")) {
        Ok(f) => f,
        Err(_) => return 1,
    };
    if unsafe { libc::flock(candado.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) } != 0 {
        return 0; // ya hay otro contando
    }
    unsafe {
        libc::signal(libc::SIGTERM, al_cerrar as *const () as libc::sighandler_t);
        libc::signal(libc::SIGINT, al_cerrar as *const () as libc::sighandler_t);
    }
    let cada: f64 = std::env::var("MOONOS_TIEMPO_CADA").ok().and_then(|v| v.parse().ok()).filter(|v: &f64| *v > 0.0).unwrap_or(15.0);
    let mut pendiente: Pendiente = HashMap::new();
    let mut reconocedor = Reconocedor::new();
    let mut antes = Instant::now();
    let mut guardado = antes;
    loop {
        // se duerme de a ratitos para cerrarse enseguida si lo piden
        let hasta = antes + Duration::from_secs_f64(cada);
        while Instant::now() < hasta {
            if SALIR.load(Ordering::SeqCst) {
                guardar(&dir, &mut pendiente);
                return 0;
            }
            std::thread::sleep(Duration::from_millis(200).min(hasta.saturating_duration_since(Instant::now())));
        }
        let ahora = Instant::now();
        // después de suspender el PC no se suma el rato dormido
        let paso = ahora.duration_since(antes).as_secs_f64().min(cada * 2.0);
        antes = ahora;
        let (apps, pausado) = config(&dir);
        if !apps.is_empty() && !pausado && !pantalla_bloqueada() {
            let dia = chrono::Local::now().date_naive().format("%Y-%m-%d").to_string();
            let mut abiertas = reconocedor.abiertas(&apps, &procesos());
            if !abiertas.is_empty() {
                abiertas.insert(TOTAL.to_string());
            }
            for app_id in abiertas {
                *pendiente.entry(app_id).or_default().entry(dia.clone()).or_insert(0.0) += paso;
            }
        }
        if ahora.duration_since(guardado).as_secs_f64() >= 60.0 || cada < 5.0 {
            guardar(&dir, &mut pendiente);
            guardado = ahora;
        }
    }
}

fn main() {
    let arg = std::env::args().nth(1).unwrap_or_default();
    if arg == "-h" || arg == "--help" {
        println!("moonos-tiempo-vigilar: cuenta en segundo plano el tiempo de uso de las apps elegidas en «Tiempo de uso».");
        println!("Datos: ~/.local/share/moonos/tiempo (MOONOS_TIEMPO_DIR). Revisa cada 15 s (MOONOS_TIEMPO_CADA).");
        return;
    }
    std::process::exit(vigilar());
}

// ---------------------------------------------------------------- pruebas

#[cfg(test)]
mod pruebas {
    use super::*;

    fn proceso(argv: &[&str], exe: &str, cgroup: &str) -> Proceso {
        Proceso { pid: 1, argv: argv.iter().map(|s| s.to_string()).collect(), exe: exe.into(), cgroup: cgroup.into() }
    }

    #[test]
    fn unidad_como_systemd() {
        assert_eq!(unidad("org.kde.konsole"), "org.kde.konsole");
        assert_eq!(unidad("moonos-tienda"), "moonos\\x2dtienda");
    }

    #[test]
    fn reconoce_apps_del_menu() {
        let mut r = Reconocedor::new();
        let app = App { id: "menu:konsole".into(), desktop: "org.kde.konsole".into(), ..Default::default() };
        let p = proceso(&["/usr/bin/konsole"], "/usr/bin/konsole",
            "0::/user.slice/user-1000.slice/user@1000.service/app.slice/app-org.kde.konsole@a1b2.service\n");
        assert!(r.coincide(&app, &p));
        let flatpak = App { id: "f".into(), desktop: "com.discordapp.Discord".into(), ..Default::default() };
        let p2 = proceso(&["discord"], "/app/discord", "0::/user.slice/app.slice/app-flatpak-com.discordapp.Discord-1234.scope\n");
        assert!(r.coincide(&flatpak, &p2));
        let otra = proceso(&["dolphin"], "/usr/bin/dolphin", "0::/user.slice/app.slice/app-org.kde.dolphin@x.service\n");
        assert!(!r.coincide(&app, &otra));
    }

    #[test]
    fn reconoce_juegos_de_steam() {
        let mut r = Reconocedor::new();
        let juego = App { id: "steam:570".into(), steam: "570".into(), ..Default::default() };
        assert!(r.coincide(&juego, &proceso(&["reaper", "SteamLaunch", "AppId=570", "--", "dota"], "/x/reaper", "")));
        assert!(!r.coincide(&juego, &proceso(&["reaper", "AppId=5700"], "/x/reaper", "")));
    }

    #[test]
    fn reconoce_programas_sueltos_y_scripts() {
        let mut r = Reconocedor::new();
        let prog = App { id: "archivo:/home/a/juego".into(), exes: vec!["/home/a/juego".into()], ..Default::default() };
        assert!(r.coincide(&prog, &proceso(&["/home/a/juego"], "/home/a/juego", "")));
        let script = App { id: "s".into(), exes: vec!["mi-app.py".into()], ..Default::default() };
        assert!(r.coincide(&script, &proceso(&["python3", "/opt/mi-app.py"], "/usr/bin/python3.13", "")));
        assert!(!r.coincide(&script, &proceso(&["python3", "/opt/otra.py"], "/usr/bin/python3.13", "")));
    }

    #[test]
    fn guarda_sumando_lo_que_habia() {
        let dir = std::env::temp_dir().join(format!("moonos-tiempo-prueba-{}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        fs::write(dir.join("uso.json"), r#"{"a": {"2026-12-13": 10.0}}"#).unwrap();
        let mut p: Pendiente = HashMap::new();
        p.entry("a".into()).or_default().insert("2026-12-13".into(), 5.04);
        p.entry("b".into()).or_default().insert("2026-12-13".into(), 2.0);
        guardar(&dir, &mut p);
        let uso = leer_json(&dir.join("uso.json"));
        assert_eq!(uso["a"]["2026-12-13"].as_f64(), Some(15.0));
        assert_eq!(uso["b"]["2026-12-13"].as_f64(), Some(2.0));
        assert!(p.is_empty());
        let _ = fs::remove_dir_all(&dir);
    }
}
