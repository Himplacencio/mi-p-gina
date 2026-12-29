"""Los textos de MoonOS para la Play Store. «python3 ficha.py» revisa los límites de Google y los escribe en ficha.txt, listos para copiar."""
import os

NOMBRE = "MoonOS Launcher"                                                                  # máximo 30
CORTA = "El día en grande, un dock que crece y fondos propios en tu pantalla de inicio."     # máximo 80
LARGA = """MoonOS cambia la pantalla de inicio de tu celular por una con el estilo de MoonOS, el sistema operativo para PC. Tus apps, tus fotos y tus chats quedan igual: solo cambia el lugar desde donde los abres.

QUÉ TRAE
• Día gigante: el día, la fecha y la hora en grande, con una letra propia.
• Dock que crece bajo tu dedo, en gris o a color. Tú eliges qué apps van.
• Isla arriba de la pantalla: controla la música que esté sonando y muestra la fecha. En diciembre cuenta los días para el año nuevo.
• Nueve fondos propios en un carrusel, o una foto tuya.
• Todas tus apps con buscador, en íconos normales o pequeños.
• Centro de control: linterna, volumen, alarmas, memoria, batería y tus juegos a mano.
• «Aligerar el celular»: te muestra qué apps ocupan más espacio, para que quites las que no usas.

TU PRIVACIDAD
• No tiene permiso de internet: nada de lo que haces en el celular sale por la app.
• No pide cuenta y no trae anuncios.
• El código es libre (GPL-3.0) y cualquiera lo puede revisar.

BUENO SABERLO
• Al abrirla, toca «Poner MoonOS como tu inicio». Para volver a tu pantalla de antes: mantén presionado el fondo, entra a Ajustes de MoonOS y toca «Pantalla de inicio».
• Cambia solo la pantalla de inicio. Dentro de las demás apps siguen la barra, el panel de notificaciones y el bloqueo de tu celular.
• En algunas marcas, los gestos para moverte por el celular solo funcionan con la pantalla de inicio de fábrica. Ahí se usan los tres botones.
• Funciona desde Android 8.

¿Encontraste una falla o tienes una idea? Escríbenos en el Discord de MoonOS: el enlace está en moonoslinux.com.
"""
NOVEDADES = """Primera versión en Google Play.
• Logo nuevo de MoonOS.
• Íconos pequeños, si quieres más apps por página.
• La isla muestra la fecha y la batería cuando no hay música."""          # máximo 500

if __name__ == "__main__":
    for n, s, m in (("nombre", NOMBRE, 30), ("descripción corta", CORTA, 80), ("descripción completa", LARGA, 4000), ("novedades", NOVEDADES, 500)):
        print(f"{n}: {len(s)} de {m}"); assert len(s) <= m, n
    a = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ficha.txt")
    open(a, "w", encoding="utf-8").write(f"NOMBRE DE LA APP\n{NOMBRE}\n\nDESCRIPCIÓN BREVE\n{CORTA}\n\nDESCRIPCIÓN COMPLETA\n{LARGA}\nNOTAS DE LA VERSIÓN\n{NOVEDADES}\n")
