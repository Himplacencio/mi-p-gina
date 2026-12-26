//! Mientras se usa un mando, la pantalla no se atenúa, no se apaga ni se bloquea.
//!
//! KDE solo cuenta como actividad el mouse y el teclado: su propio detector de mandos no evitó el bloqueo en las
//! pruebas (moonos-mando.yml). Aquí, al tocar un botón, un gatillo o una palanca, se le pide al escritorio que no se
//! bloquee; tras ESPERA sin tocar el mando se retira el pedido y el bloqueo vuelve a contar como siempre.
//!
//! Liviano: sin mando conectado solo mira cada 10 s si cambió /dev/input; con mando, el núcleo avisa de los botones y
//! las palancas se consultan cada 2 s (nada de leer cada movimiento). No guarda ni manda nada de lo que se toca.
use crate::bus::{Bus, Dato};
use std::collections::{BTreeMap, BTreeSet};
use std::fs::{self, File, OpenOptions};
use std::io::{self, ErrorKind, Read};
use std::os::fd::AsRawFd;
use std::os::unix::fs::{MetadataExt, OpenOptionsExt};
use std::path::PathBuf;
use std::time::{Duration, Instant};

const ESPERA: Duration = Duration::from_secs(60); // sin tocar el mando para dar por terminado el juego
const CARPETA: &str = "/dev/input";
const MOVIDO: f64 = 0.15; // cuánto tiene que moverse una palanca (parte de su recorrido): menos que eso es ruido
const EV_KEY: u16 = 1;
const EV_ABS: u32 = 3;
const EVIOCSMASK: u32 = 0x4010_4593;

#[repr(C)]
#[derive(Default)]
struct Eje { valor: i32, min: i32, max: i32, ruido: i32, plano: i32, resolucion: i32 }

#[repr(C)]
struct Mascara { tipo: u32, largo: u32, codigos: u64 }

/// El número de una consulta de lectura al núcleo sobre un dispositivo de entrada.
fn lectura(n: u32, largo: usize) -> u32 {
    2 << 30 | (largo as u32) << 16 | (b'E' as u32) << 8 | n
}

fn pide<T>(f: &File, n: u32, a: *mut T) -> io::Result<()> {
    if unsafe { libc::ioctl(f.as_raw_fd(), n as _, a) } < 0 { Err(io::Error::last_os_error()) } else { Ok(()) }
}

/// Qué teclas o ejes tiene.
fn tiene(f: &File, tipo: u32) -> io::Result<Vec<u32>> {
    let mut b = [0u8; 96];
    pide(f, lectura(0x20 + tipo, b.len()), b.as_mut_ptr())?;
    Ok((0..b.len() as u32 * 8).filter(|k| b[(k / 8) as usize] >> (k % 8) & 1 == 1).collect())
}

fn eje(f: &File, n: u32) -> io::Result<Eje> {
    let mut e = Eje::default();
    pide(f, lectura(0x40 + n, std::mem::size_of::<Eje>()), &mut e).map(|_| e)
}

struct Mando { f: File, ejes: Vec<(u32, f64, i32)> }

impl Mando {
    /// None si es otra cosa (teclado, mouse, botón de encendido…).
    fn abre(ruta: &PathBuf) -> io::Result<Option<Mando>> {
        let f = OpenOptions::new().read(true).custom_flags(libc::O_NONBLOCK | libc::O_CLOEXEC).open(ruta)?;
        if !tiene(&f, EV_KEY as u32).unwrap_or_default().iter().any(|k| (0x120..0x140).contains(k)) {
            return Ok(None);
        }
        let mut ejes = Vec::new();
        for n in tiene(&f, EV_ABS).unwrap_or_default().into_iter().filter(|n| *n < 64) {
            let e = eje(&f, n)?;
            ejes.push((n, (e.max as f64 - e.min as f64).max(1.0), e.valor));
        }
        // que el núcleo no nos despierte por cada temblor de las palancas: solo por los botones
        let nada = [0u8; 8];
        let mut m = Mascara { tipo: EV_ABS, largo: 8, codigos: nada.as_ptr() as u64 };
        let _ = pide(&f, EVIOCSMASK, &mut m);
        Ok(Some(Mando { f, ejes }))
    }

    fn nombre(&self) -> String {
        let mut b = [0u8; 128];
        let _ = pide(&self.f, lectura(6, b.len()), b.as_mut_ptr());
        String::from_utf8_lossy(b.split(|c| *c == 0).next().unwrap_or(&[])).into_owned()
    }

    /// ¿Se tocó algo desde la última vez?
    fn usado(&mut self) -> io::Result<bool> {
        const T: usize = std::mem::size_of::<libc::input_event>();
        let (mut si, mut b) = (false, [0u8; T * 32]);
        loop {
            match self.f.read(&mut b) {
                Ok(0) => return Err(ErrorKind::UnexpectedEof.into()),
                // cada aviso termina en tipo (2 bytes), código (2) y valor (4)
                Ok(n) => for e in b[..n].chunks_exact(T) { si |= u16::from_ne_bytes([e[T - 8], e[T - 7]]) == EV_KEY && i32::from_ne_bytes([e[T - 4], e[T - 3], e[T - 2], e[T - 1]]) == 1; },
                Err(e) if e.kind() == ErrorKind::WouldBlock => break,
                Err(e) if e.kind() == ErrorKind::Interrupted => continue,
                Err(e) => return Err(e),
            }
        }
        for (n, recorrido, antes) in self.ejes.iter_mut() {
            let v = eje(&self.f, *n)?.valor;
            if (v as f64 - *antes as f64).abs() > MOVIDO * *recorrido {
                *antes = v;
                si = true;
            }
        }
        Ok(si)
    }
}

/// El pedido de «no bloquear».
#[derive(Default)]
struct Pantalla { bus: Option<Bus>, pedido: Option<u32> }

impl Pantalla {
    fn llama(&mut self, metodo: &str, datos: &[Dato]) -> io::Result<Vec<u8>> {
        if self.bus.is_none() {
            self.bus = Some(Bus::abre()?);
        }
        let r = self.bus.as_mut().unwrap().llama("org.freedesktop.ScreenSaver", "/ScreenSaver", "org.freedesktop.ScreenSaver", metodo, datos);
        if r.is_err() {
            self.bus = None; // la próxima vez se conecta de nuevo
        }
        r
    }

    fn despierta(&mut self, si: bool) {
        let r = match (si, self.pedido) {
            (true, None) => self.llama("Inhibit", &[Dato::Texto("MoonOS"), Dato::Texto("Estás usando un mando")]).map(|b| self.pedido = b.get(..4).map(|n| u32::from_le_bytes([n[0], n[1], n[2], n[3]]))),
            (false, Some(n)) => {
                self.pedido = None;
                self.llama("UnInhibit", &[Dato::Numero(n)]).map(|_| ())
            }
            _ => Ok(()),
        };
        if let Err(e) = r {
            eprintln!("moonos-vigia: {e}");
        }
    }
}

pub fn vigila() {
    let (mut mandos, mut vistos): (BTreeMap<PathBuf, Mando>, BTreeSet<PathBuf>) = Default::default();
    let (mut cambio, mut revisar, mut ultimo, mut pantalla) = (None, Instant::now(), None::<Instant>, Pantalla::default());
    loop {
        let ahora = Instant::now();
        let c = fs::metadata(CARPETA).ok().map(|m| (m.mtime(), m.mtime_nsec()));
        if c != cambio { // se conectó o desconectó algo (el permiso puede tardar un momento: se insiste un rato)
            (cambio, revisar) = (c, ahora + Duration::from_secs(12));
            vistos = mandos.keys().cloned().collect();
        }
        if ahora < revisar {
            for d in fs::read_dir(CARPETA).into_iter().flatten().flatten() {
                let ruta = d.path();
                if vistos.contains(&ruta) || !d.file_name().to_string_lossy().starts_with("event") {
                    continue;
                }
                let Ok(m) = Mando::abre(&ruta) else { continue }; // solo los que esta persona puede leer
                vistos.insert(ruta.clone());
                if let Some(m) = m {
                    println!("moonos-vigia: conectado {}", m.nombre());
                    mandos.insert(ruta, m);
                }
            }
        }
        mandos.retain(|ruta, m| match m.usado() {
            Ok(si) => {
                if si { ultimo = Some(ahora); }
                true
            }
            Err(_) => { // se desconectó; si se vuelve a conectar, puede quedar con el mismo nombre
                vistos.remove(ruta);
                revisar = ahora + Duration::from_secs(12);
                false
            }
        });
        let jugando = ultimo.is_some_and(|u| ahora - u < ESPERA);
        pantalla.despierta(jugando);
        if jugando {
            std::thread::sleep(Duration::from_secs(10)); // ya se sabe que está jugando: no hace falta mirar más seguido
        } else if !mandos.is_empty() {
            let mut p: Vec<libc::pollfd> = mandos.values().map(|m| libc::pollfd { fd: m.f.as_raw_fd(), events: libc::POLLIN, revents: 0 }).collect();
            unsafe { libc::poll(p.as_mut_ptr(), p.len() as _, 2000) };
        } else {
            std::thread::sleep(Duration::from_secs(if ahora < revisar { 2 } else { 10 }));
        }
    }
}
