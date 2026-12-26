//! Lo de MoonOS que queda siempre encendido, en un programa chico: antes eran dos procesos de Python.
//!   moonos-vigia tiempo   cuenta cuánto se usa cada app elegida en «Tiempo de uso»
//!   moonos-vigia mando    mientras se usa un mando, la pantalla no se apaga ni se bloquea
mod bus;
mod mando;
mod tiempo;

use std::time::Duration;

/// Espera, y dice si mientras tanto pidieron cerrar el programa (así se alcanza a guardar).
pub fn duerme(d: Duration) -> bool {
    unsafe {
        let mut s: libc::sigset_t = std::mem::zeroed();
        cierres(&mut s);
        let t = libc::timespec { tv_sec: d.as_secs() as _, tv_nsec: d.subsec_nanos() as _ };
        libc::sigtimedwait(&s, std::ptr::null_mut(), &t) > 0
    }
}

unsafe fn cierres(s: *mut libc::sigset_t) {
    libc::sigemptyset(s);
    libc::sigaddset(s, libc::SIGTERM);
    libc::sigaddset(s, libc::SIGINT);
}

fn main() {
    let que = std::env::args().nth(1).unwrap_or_default();
    if que == "tiempo" {
        unsafe {
            let mut s: libc::sigset_t = std::mem::zeroed();
            cierres(&mut s);
            libc::sigprocmask(libc::SIG_BLOCK, &s, std::ptr::null_mut());
        }
    }
    match que.as_str() {
        "tiempo" => tiempo::vigila(),
        "mando" => mando::vigila(),
        // para comparar con moonos-tiempo en las pruebas: lee casos por la entrada y dice qué apps reconoce
        "coincide" => tiempo::compara(),
        _ => {
            eprintln!("Uso: moonos-vigia tiempo|mando");
            std::process::exit(2);
        }
    }
}
