#!/bin/bash
# Arma la app que guarda los íconos del celular virtual (solo para el video).  ANDROID_HOME=… bash construir.sh [salida.apk]
set -e
cd "$(dirname "$0")"; SAL=$(realpath -m "${1:-/tmp/iconos.apk}"); T=$(mktemp -d); H="${ANDROID_HOME:?Falta ANDROID_HOME}"
B="$H/build-tools/$(ls "$H/build-tools" | sort -V | tail -1)"; P="$H/platforms/$(ls "$H/platforms" | sort -V | tail -1)/android.jar"; export JAVA_TOOL_OPTIONS=
"$B/aapt2" link -o "$T/a.apk" -I "$P" --manifest AndroidManifest.xml
javac -nowarn -Xlint:-options -source 17 -target 17 -encoding UTF-8 -classpath "$P" -d "$T/clases" src/*.java
"$B/d8" --release --min-api 31 --lib "$P" --output "$T" $(find "$T/clases" -name '*.class')
(cd "$T" && zip -q -j a.apk classes.dex); "$B/zipalign" -p -f 4 "$T/a.apk" "$T/b.apk"
mkdir -p "$HOME/.android"; [ -f "$HOME/.android/prueba-moonos.jks" ] || keytool -genkeypair -keystore "$HOME/.android/prueba-moonos.jks" -storepass prueba -keypass prueba -alias p -keyalg RSA -validity 9999 -dname CN=prueba 2>/dev/null
"$B/apksigner" sign --ks "$HOME/.android/prueba-moonos.jks" --ks-pass pass:prueba --out "$SAL" "$T/b.apk"; rm -f "$SAL.idsig"; rm -rf "$T"; ls -la "$SAL"
