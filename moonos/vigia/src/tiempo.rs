//! Tiempo de uso: cada 15 segundos mira qué apps elegidas (o todas, con «Contar todas») están abiertas y suma el rato. La
//! ventana y los datos son de moonos-tiempo (Python): las reglas para reconocer una app tienen que ser las mismas en los dos.
use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, HashSet};
use std::io::Read;
use std::os::fd::AsRawFd;
use std::os::unix::fs::MetadataExt;
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant};
use std::{env, fs, io};

/// En uso.json: el tiempo con al menos una app abierta.
const TOTAL: &str = "_alguna";

pub struct Proceso {
    pub pid: u32,
    pub argv: Vec<String>,
    pub exe: String,
    pub cgroup: String,
}

fn base(ruta: &str) -> &str {
    ruta.rsplit('/').next().unwrap_or(ruta)
}

/// «python3 /ruta/app.py» cuenta como app.py, no como Python.
fn interprete(n: &str) -> bool {
    match n {
        "bash" | "sh" | "dash" | "zsh" | "perl" | "ruby" | "node" | "java" | "mono" => true,
        "wine" | "wine64" | "wine-preloader" | "wine64-preloader" => true,
        _ => n.strip_prefix("python").is_some_and(|r| r.chars().all(|c| c.is_ascii_digit() || c == '.')),
    }
}

/// Cómo escribe systemd un nombre en sus unidades: «-» pasa a «\x2d».
fn unidad(n: &str) -> String {
    let mut s = String::new();
    for c in n.chars() {
        if c.is_alphanumeric() || matches!(c, ':' | '_' | '.') {
            s.push(c);
        } else {
            s.push_str(&format!("\\x{:02x}", c as u32));
        }
    }
    s
}

/// Plasma abre cada app en su propia unidad: «app-<id>@….service» o «app-<id>-….scope» (con algo más adelante,
/// como «app-flatpak-<id>-….scope»).
fn de_la_unidad(cgroup: &str, desktop: &str) -> bool {
    let ids = [desktop.to_string(), unidad(desktop)];
    cgroup.lines().any(|l| {
        let Some(resto) = l.rfind('/').and_then(|i| l[i..].strip_prefix("/app-")) else { return false };
        ids.iter().any(|id| {
            resto.match_indices(id.as_str()).any(|(i, _)| {
                let (antes, cola) = (&resto[..i], &resto[i + id.len()..]);
                let bien = antes.is_empty() || antes.ends_with('-') && !antes.contains('@');
                let servicio = cola.starts_with('@') && cola.ends_with(".service");
                let grupo = cola.strip_prefix('-').and_then(|c| c.strip_suffix(".scope")).is_some_and(|m| !m.contains('-'));
                bien && (servicio || grupo)
            })
        })
    })
}

fn entorno(pid: u32, clave: &str) -> Option<String> {
    let d = fs::read(format!("/proc/{pid}/environ")).ok()?;
    let c = format!("{clave}=");
    d.split(|b| *b == 0).find_map(|x| String::from_utf8_lossy(x).strip_prefix(&c).map(str::to_string))
}

fn texto<'a>(app: &'a Value, clave: &str) -> &'a str {
    app[clave].as_str().unwrap_or("")
}

pub fn coincide(app: &Value, p: &Proceso) -> bool {
    let steam = texto(app, "steam");
    if !steam.is_empty() {
        let id = format!("AppId={steam}"); // Steam lanza cada juego con «reaper … AppId=N»
        return p.argv.contains(&id);
    }
    let d = texto(app, "desktop");
    if !d.is_empty() && de_la_unidad(&p.cgroup, d) {
        return true; // abierta desde el menú, el dock o KRunner
    }
    let exes: Vec<&str> = app["exes"].as_array().map(|l| l.iter().filter_map(Value::as_str).collect()).unwrap_or_default();
    if exes.is_empty() {
        return false;
    }
    let mut cand = vec![p.exe.as_str(), p.argv[0].as_str()];
    if interprete(base(if p.exe.is_empty() { &p.argv[0] } else { &p.exe })) && p.argv.len() > 1 {
        cand.push(&p.argv[1]);
    }
    if cand.iter().any(|c| !c.is_empty() && (exes.contains(c) || exes.contains(&base(c)))) {
        return true;
    }
    let arch = texto(app, "archivo");
    // lo que corre adentro de un AppImage
    arch.to_lowercase().ends_with(".appimage") && p.exe.contains("/.mount_") && entorno(p.pid, "APPIMAGE").as_deref() == Some(arch)
}

fn procesos() -> Vec<Proceso> {
    let (mio, yo) = (unsafe { libc::getuid() }, std::process::id());
    let Ok(l) = fs::read_dir("/proc") else { return Vec::new() };
    l.flatten().filter_map(|d| {
        let pid: u32 = d.file_name().to_str()?.parse().ok()?;
        let r = d.path();
        if pid == yo || fs::metadata(&r).ok()?.uid() != mio {
            return None;
        }
        let argv: Vec<String> = fs::read(r.join("cmdline")).ok()?.split(|b| *b == 0).filter(|a| !a.is_empty()).map(|a| String::from_utf8_lossy(a).into_owned()).collect();
        if argv.is_empty() {
            return None; // hilos del núcleo
        }
        let exe = fs::read_link(r.join("exe")).map(|e| e.to_string_lossy().into_owned()).unwrap_or_default();
        let exe = exe.strip_suffix(" (deleted)").unwrap_or(&exe).to_string();
        let cgroup = String::from_utf8_lossy(&fs::read(r.join("cgroup")).ok()?).into_owned();
        Some(Proceso { pid, argv, exe, cgroup })
    }).collect()
}

/// Corre un programa corto y devuelve lo que escribió. Si se pasa del tiempo, lo cierra.
fn corre(prog: &str, args: &[&str], segundos: u64) -> Option<String> {
    let mut h = std::process::Command::new(prog).args(args)
        .stdin(std::process::Stdio::null()).stdout(std::process::Stdio::piped()).stderr(std::process::Stdio::null()).spawn().ok()?;
    let fin = Instant::now() + Duration::from_secs(segundos);
    loop {
        match h.try_wait() {
            Ok(Some(_)) => break,
            Ok(None) if Instant::now() < fin => std::thread::sleep(Duration::from_millis(5)),
            _ => {
                let _ = h.kill();
                let _ = h.wait();
                return None;
            }
        }
    }
    let mut s = String::new();
    h.stdout.take()?.read_to_string(&mut s).ok()?;
    Some(s)
}

fn bloqueada() -> bool {
    let Ok(sesion) = env::var("XDG_SESSION_ID") else { return false };
    !sesion.is_empty() && corre("loginctl", &["show-session", &sesion, "-p", "LockedHint", "--value"], 3).is_some_and(|s| s.trim() == "yes")
}

/// Todas las apps instaladas, para «Contar todas». La lista la hace moonos-tiempo --catalogo; aquí solo se mira si las
/// carpetas de donde salió cambiaron (se instaló o se quitó algo) y, si es así, se le pide de nuevo.
struct Catalogo {
    ruta: PathBuf,
    leido: Option<(i64, i64)>,
    datos: Value,
    pedido: Option<Instant>,
}

impl Catalogo {
    fn fecha(&self) -> Option<(i64, i64)> {
        fs::metadata(&self.ruta).ok().map(|m| (m.mtime(), m.mtime_nsec()))
    }

    fn lee(&mut self) {
        let f = self.fecha();
        if f != self.leido {
            self.datos = lee(&self.ruta);
            self.leido = f;
        }
    }

    fn viejo(&self) -> bool {
        self.datos["carpetas"].as_object().map_or(true, |c| c.iter().any(|(d, t)| fs::metadata(d).map(|m| m.mtime()).ok() != t.as_i64()))
    }

    fn apps(&mut self) -> &[Value] {
        self.lee();
        // como mucho cada 5 minutos: mientras Steam descarga, su carpeta cambia a cada rato
        if self.pedido.map_or(true, |p| p.elapsed().as_secs() >= 300) && self.viejo() {
            let prog = env::var("MOONOS_TIEMPO_PROGRAMA").unwrap_or_else(|_| "/usr/local/bin/moonos-tiempo".into());
            corre(&prog, &["--catalogo"], 30);
            self.pedido = Some(Instant::now());
            self.lee();
        }
        self.datos["apps"].as_array().map_or(&[], Vec::as_slice)
    }
}

/// La fecha de hoy según el reloj del PC, como 2026-12-26.
fn hoy() -> String {
    unsafe {
        let (t, mut l): (_, libc::tm) = (libc::time(std::ptr::null_mut()), std::mem::zeroed());
        libc::localtime_r(&t, &mut l);
        format!("{:04}-{:02}-{:02}", l.tm_year + 1900, l.tm_mon + 1, l.tm_mday)
    }
}

fn lee(ruta: &Path) -> Value {
    fs::read(ruta).ok().and_then(|b| serde_json::from_slice(&b).ok()).unwrap_or(Value::Null)
}

fn escribe(ruta: &Path, v: &Value) -> io::Result<()> {
    let mut b = Vec::new();
    let mut s = serde_json::Serializer::with_formatter(&mut b, serde_json::ser::PrettyFormatter::with_indent(b" "));
    serde::Serialize::serialize(v, &mut s)?;
    let tmp = PathBuf::from(format!("{}.tmp", ruta.display()));
    fs::write(&tmp, b)?;
    fs::rename(tmp, ruta)
}

/// Suma lo que falta guardar. Se lee de nuevo cada vez: la ventana pudo borrar algo.
fn guarda(ruta: &Path, falta: &mut BTreeMap<(String, String), f64>) {
    if falta.is_empty() {
        return;
    }
    let mut uso = match lee(ruta) {
        Value::Object(m) => m,
        _ => Map::new(),
    };
    for ((app, dia), s) in falta.iter() {
        let a = uso.entry(app.clone()).or_insert_with(|| json!({}));
        if !a.is_object() {
            *a = json!({});
        }
        let v = a[dia.as_str()].as_f64().unwrap_or(0.0) + s;
        a[dia.as_str()] = json!((v * 10.0).round() / 10.0);
    }
    match escribe(ruta, &Value::Object(uso)) {
        Ok(()) => falta.clear(),
        Err(e) => eprintln!("moonos-vigia: no se pudo guardar el tiempo de uso: {e}"), // se intenta de nuevo al minuto
    }
}

pub fn vigila() {
    let dir = match env::var_os("MOONOS_TIEMPO_DIR").filter(|d| !d.is_empty()) {
        Some(d) => PathBuf::from(d),
        None => PathBuf::from(env::var_os("HOME").unwrap_or_default()).join(".local/share/moonos/tiempo"),
    };
    let cada = env::var("MOONOS_TIEMPO_CADA").ok().and_then(|s| s.parse::<f64>().ok()).filter(|s| *s > 0.0).unwrap_or(15.0);
    let candado = match fs::create_dir_all(&dir).and_then(|_| fs::File::create(dir.join(".vigilando"))) {
        Ok(f) => f,
        Err(e) => {
            eprintln!("moonos-vigia: {}: {e}", dir.display());
            std::process::exit(1);
        }
    };
    if unsafe { libc::flock(candado.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) } != 0 {
        return; // ya hay otro contando
    }
    let (apps, uso) = (dir.join("apps.json"), dir.join("uso.json"));
    let mut falta = BTreeMap::new();
    let mut catalogo = Catalogo { ruta: dir.join("catalogo.json"), leido: None, datos: Value::Null, pedido: None };
    let (mut antes, mut guardado) = (Instant::now(), Instant::now());
    loop {
        let sal = crate::duerme(Duration::from_secs_f64(cada));
        if sal {
            guarda(&uso, &mut falta);
            return;
        }
        let ahora = Instant::now();
        let paso = (ahora - antes).as_secs_f64().min(cada * 2.0); // después de suspender no se suma el rato dormido
        antes = ahora;
        let c = lee(&apps);
        let vacia = Vec::new();
        let elegidas = c["apps"].as_array().unwrap_or(&vacia);
        let todas = c["todas"].as_bool().unwrap_or(false);
        if (todas || !elegidas.is_empty()) && !c["pausado"].as_bool().unwrap_or(false) && !bloqueada() {
            let mut lista: Vec<&Value> = elegidas.iter().collect();
            if todas {
                let mut fuera: HashSet<&str> = elegidas.iter().map(|a| texto(a, "id")).collect();
                fuera.extend(c["ocultas"].as_array().unwrap_or(&vacia).iter().filter_map(Value::as_str));
                let juegos: HashSet<&str> = elegidas.iter().map(|a| texto(a, "steam")).filter(|s| !s.is_empty()).collect();
                lista.extend(catalogo.apps().iter().filter(|a| !fuera.contains(texto(a, "id")) && !juegos.contains(texto(a, "steam"))));
            }
            let (dia, mut p) = (hoy(), procesos());
            if todas {
                // un navegador son decenas de procesos iguales: basta con mirar uno de cada clase
                p.sort_unstable_by(|a, b| (&a.exe, &a.cgroup, &a.argv).cmp(&(&b.exe, &b.cgroup, &b.argv)));
                p.dedup_by(|a, b| !a.exe.contains("/.mount_") && a.exe == b.exe && a.cgroup == b.cgroup && a.argv[0] == b.argv[0]
                    && a.argv.get(1) == b.argv.get(1) && !a.argv.iter().any(|x| x.starts_with("AppId=")));
            }
            let mut ids: Vec<&str> = lista.iter().filter(|a| p.iter().any(|x| coincide(a, x))).map(|a| texto(a, "id")).filter(|i| !i.is_empty()).collect();
            ids.sort_unstable();
            ids.dedup();
            if !ids.is_empty() {
                ids.push(TOTAL); // el rato con alguna app abierta, sin sumar dos veces
            }
            for id in ids {
                *falta.entry((id.to_string(), dia.clone())).or_insert(0.0) += paso;
            }
        }
        if guardado.elapsed().as_secs() >= 60 || cada < 5.0 {
            guarda(&uso, &mut falta);
            guardado = ahora;
        }
    }
}

/// Casos por la entrada, uno por línea: {"app": {…}, "p": {"pid", "argv", "exe", "cgroup"}}. Escribe 1 o 0 por cada uno.
pub fn compara() {
    for l in io::stdin().lines().map_while(Result::ok) {
        let Ok(v) = serde_json::from_str::<Value>(&l) else { continue };
        let p = &v["p"];
        let q = Proceso {
            pid: p["pid"].as_u64().unwrap_or(0) as u32,
            argv: p["argv"].as_array().map(|a| a.iter().filter_map(|s| s.as_str().map(str::to_string)).collect()).unwrap_or_default(),
            exe: texto(p, "exe").to_string(),
            cgroup: texto(p, "cgroup").to_string(),
        };
        println!("{}", coincide(&v["app"], &q) as u8);
    }
}
