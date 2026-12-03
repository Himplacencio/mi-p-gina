# MoonBrowser · prototipo 0.1

Navegador experimental para MoonOS. Motor QtWebEngine del sistema, interfaz PyQt6.
No sustituye Firefox ni forma parte de la ISO todavía.

## Probar en una VM de MoonOS / Arch

```bash
sudo pacman -Syu --needed python-pyqt6 python-pyqt6-webengine
python moonos/browser/moonbrowser.py
```

Ejecutar como usuario normal, nunca como root. Mantener el sandbox de Chromium habilitado.
Dependencias y disponibilidad deben verificarse en la VM.

## Implementado en código (pendiente de prueba gráfica)

- Navegación HTTPS, búsqueda DuckDuckGo, pestañas, recarga, atrás/adelante.
- Perfil persistente independiente, diálogo de descargas.
- MoonShield básico: bloqueo de cinco dominios publicitarios/rastreadores en subrecursos.
- Tema morado y atajos Ctrl+L/T/W/R.

## Pendiente antes de distribuir

- Pruebas de navegación, TLS, permisos, ventanas emergentes, descargas y persistencia.
- Motor de filtros con listas mantenidas y excepciones por sitio; no se garantiza bloqueo de anuncios de vídeo.
- Marcadores, historial visible, gestión de descargas y preferencias.
- Suspensión de pestañas, modo gaming, integración Luna.
- Medir RAM/CPU en igualdad de condiciones frente a Brave y Firefox; no publicar cifras inventadas.
- Empaquetado opcional, actualizaciones del motor, licencias y revisión de seguridad.

No grabar demostraciones ficticias como producto terminado. Grabar la aplicación ejecutándose en una VM, con páginas de prueba y datos no personales.
