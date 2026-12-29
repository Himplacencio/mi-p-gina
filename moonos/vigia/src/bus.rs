//! Lo justo de D-Bus para pedirle al escritorio que no bloquee la pantalla. El pedido vale mientras esta conexión siga
//! abierta: si el programa se cierra, el escritorio lo retira solo.
use std::io::{Error, ErrorKind, Read, Result, Write};
use std::os::linux::net::SocketAddrExt;
use std::os::unix::net::{SocketAddr, UnixStream};
use std::time::Duration;

const MAXIMO: usize = 1 << 20;

pub enum Dato<'a> {
    Texto(&'a str),
    Numero(u32),
}

pub struct Bus {
    s: UnixStream,
    n: u32,
}

fn mal(s: impl Into<String>) -> Error {
    Error::new(ErrorKind::Other, s.into())
}

fn alinea(b: &mut Vec<u8>, a: usize) {
    while b.len() % a != 0 {
        b.push(0);
    }
}

fn pon_texto(b: &mut Vec<u8>, s: &str) {
    alinea(b, 4);
    b.extend((s.len() as u32).to_le_bytes());
    b.extend(s.as_bytes());
    b.push(0);
}

/// Los valores escapados de una dirección: «%2d» es «-».
fn suelta(s: &str) -> String {
    let (b, mut o, mut i) = (s.as_bytes(), Vec::new(), 0);
    while i < b.len() {
        let h = if b[i] == b'%' { s.get(i + 1..i + 3).and_then(|x| u8::from_str_radix(x, 16).ok()) } else { None };
        o.push(h.unwrap_or(b[i]));
        i += if h.is_some() { 3 } else { 1 };
    }
    String::from_utf8_lossy(&o).into_owned()
}

fn conecta() -> Result<UnixStream> {
    let uid = unsafe { libc::getuid() };
    let dir = std::env::var("DBUS_SESSION_BUS_ADDRESS").unwrap_or_else(|_| format!("unix:path=/run/user/{uid}/bus"));
    let mut ultimo = mal("no hay una dirección de D-Bus que sirva");
    for una in dir.split(';') {
        let Some(r) = una.strip_prefix("unix:") else { continue };
        for (k, v) in r.split(',').filter_map(|x| x.split_once('=')) {
            let v = suelta(v);
            let r = match k {
                "path" => UnixStream::connect(&v),
                "abstract" => SocketAddr::from_abstract_name(v.as_bytes()).and_then(|a| UnixStream::connect_addr(&a)),
                _ => continue,
            };
            match r {
                Ok(s) => return Ok(s),
                Err(e) => ultimo = e,
            }
        }
    }
    Err(ultimo)
}

impl Bus {
    pub fn abre() -> Result<Bus> {
        let mut s = conecta()?;
        s.set_read_timeout(Some(Duration::from_secs(5)))?;
        s.set_write_timeout(Some(Duration::from_secs(5)))?;
        let uid: String = unsafe { libc::getuid() }.to_string().bytes().map(|b| format!("{b:02x}")).collect();
        s.write_all(format!("\0AUTH EXTERNAL {uid}\r\n").as_bytes())?;
        let mut l = Vec::new();
        while !l.ends_with(b"\r\n") {
            let mut b = [0];
            s.read_exact(&mut b)?;
            l.push(b[0]);
            if l.len() > 512 {
                return Err(mal("respuesta rara de D-Bus"));
            }
        }
        if !l.starts_with(b"OK ") {
            return Err(mal("D-Bus no aceptó la conexión"));
        }
        s.write_all(b"BEGIN\r\n")?;
        let mut b = Bus { s, n: 0 };
        b.llama("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "Hello", &[])?;
        Ok(b)
    }

    /// Llama a un método y espera la respuesta: devuelve el cuerpo, sin interpretar.
    pub fn llama(&mut self, quien: &str, ruta: &str, interfaz: &str, metodo: &str, datos: &[Dato]) -> Result<Vec<u8>> {
        self.n += 1;
        let (mut cuerpo, mut firma) = (Vec::new(), String::new());
        for d in datos {
            match d {
                Dato::Texto(s) => {
                    pon_texto(&mut cuerpo, s);
                    firma.push('s');
                }
                Dato::Numero(n) => {
                    alinea(&mut cuerpo, 4);
                    cuerpo.extend(n.to_le_bytes());
                    firma.push('u');
                }
            }
        }
        let mut m = vec![b'l', 1, 0, 1];
        m.extend((cuerpo.len() as u32).to_le_bytes());
        m.extend(self.n.to_le_bytes());
        m.extend([0; 4]); // aquí va el largo de los campos
        for (c, tipo, v) in [(1u8, b'o', ruta), (2, b's', interfaz), (3, b's', metodo), (6, b's', quien)] {
            alinea(&mut m, 8);
            m.extend([c, 1, tipo, 0]);
            pon_texto(&mut m, v);
        }
        if !firma.is_empty() {
            alinea(&mut m, 8);
            m.extend([8, 1, b'g', 0, firma.len() as u8]);
            m.extend(firma.as_bytes());
            m.push(0);
        }
        let largo = (m.len() - 16) as u32;
        m[12..16].copy_from_slice(&largo.to_le_bytes());
        alinea(&mut m, 8);
        m.extend(cuerpo);
        self.s.write_all(&m)?;
        // lo que llegue y no sea nuestra respuesta (avisos del propio D-Bus) se lee y se deja pasar
        for _ in 0..256 {
            let (tipo, a_cual, cuerpo) = self.recibe()?;
            if a_cual != Some(self.n) {
                continue;
            }
            return match tipo {
                2 => Ok(cuerpo),
                _ => Err(mal(if cuerpo.len() > 5 { String::from_utf8_lossy(&cuerpo[4..cuerpo.len() - 1]).into_owned() } else { format!("{metodo} falló") })),
            };
        }
        Err(mal("D-Bus no contestó"))
    }

    /// Un mensaje: su tipo, a qué llamada responde y su cuerpo.
    fn recibe(&mut self) -> Result<(u8, Option<u32>, Vec<u8>)> {
        let mut c = [0u8; 16];
        self.s.read_exact(&mut c)?;
        let grande = c[0] == b'B';
        let num = |b: &[u8]| { let x = [b[0], b[1], b[2], b[3]]; if grande { u32::from_be_bytes(x) } else { u32::from_le_bytes(x) } };
        let (cuerpo, campos) = (num(&c[4..]) as usize, num(&c[12..]) as usize);
        if cuerpo > MAXIMO || campos > MAXIMO {
            return Err(mal("mensaje de D-Bus demasiado grande"));
        }
        let (relleno, mut r) = ((8 - campos % 8) % 8, vec![0; campos]);
        self.s.read_exact(&mut r)?;
        let mut resto = vec![0; relleno + cuerpo];
        self.s.read_exact(&mut resto)?;
        // los campos: código, firma y valor, cada uno empezando en un múltiplo de 8
        let (mut i, mut a_cual) = (0, None);
        while i + 4 <= r.len() {
            let (codigo, tipo) = (r[i], r[i + 2]);
            i += 4;
            let largo = match tipo {
                b'u' | b'h' => 4,
                b'g' => 2 + *r.get(i).ok_or_else(|| mal("mensaje cortado"))? as usize,
                b's' | b'o' if i + 4 <= r.len() => 5 + num(&r[i..]) as usize,
                _ => break, // un campo que no conocemos: el que buscamos ya pasó o no está
            };
            if codigo == 5 && tipo == b'u' && i + 4 <= r.len() {
                a_cual = Some(num(&r[i..]));
            }
            i = (i + largo + 7) / 8 * 8;
        }
        resto.drain(..relleno);
        Ok((c[1], a_cual, resto))
    }
}

#[cfg(test)]
mod pruebas {
    use super::*;
    /// Con un D-Bus de verdad y un escritorio de mentira: dbus-run-session -- bash prueba-bus.sh
    #[test]
    #[ignore]
    fn pide_y_retira() {
        let mut b = Bus::abre().unwrap();
        let q = ("org.freedesktop.ScreenSaver", "/ScreenSaver", "org.freedesktop.ScreenSaver");
        let r = b.llama(q.0, q.1, q.2, "Inhibit", &[Dato::Texto("MoonOS"), Dato::Texto("Estás usando un mando ñ")]).unwrap();
        assert_eq!(r, 4242u32.to_le_bytes());
        assert!(b.llama(q.0, q.1, q.2, "NoExiste", &[]).is_err()); // un error se dice y la conexión sigue sirviendo
        b.llama(q.0, q.1, q.2, "UnInhibit", &[Dato::Numero(4242)]).unwrap();
        assert!(b.llama("org.no.existe", "/", "org.no", "Nada", &[]).is_err());
    }
}
