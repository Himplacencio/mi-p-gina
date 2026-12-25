#!/bin/bash
# Arma la app de mentira que usa probar-completa.sh: prueba/construir.sh salida.apk
set -e; cd "$(dirname "$0")"; SAL=$(realpath -m "$1"); T=$(mktemp -d); H="${ANDROID_HOME:?Falta ANDROID_HOME}"; export JAVA_TOOL_OPTIONS=
B="$H/build-tools/$(ls "$H/build-tools" | sort -V | tail -1)"; P="$H/platforms/$(ls "$H/platforms" | sort -V | tail -1)/android.jar"; K="$HOME/.android/prueba-moonos.jks"; mkdir -p "$HOME/.android"
[ -f "$K" ] || keytool -genkeypair -keystore "$K" -storepass prueba -keypass prueba -alias p -keyalg RSA -validity 9999 -dname CN=prueba 2>/dev/null
"$B/aapt2" compile --dir res -o "$T/res.zip"; "$B/aapt2" link -o "$T/a.apk" -I "$P" --manifest AndroidManifest.xml "$T/res.zip"; javac -nowarn -Xlint:-options -source 17 -target 17 -encoding UTF-8 -classpath "$P" -d "$T/clases" $(find src -name '*.java')
"$B/d8" --release --min-api 26 --lib "$P" --output "$T" $(find "$T/clases" -name '*.class'); (cd "$T" && zip -q -j a.apk classes.dex); "$B/zipalign" -f 4 "$T/a.apk" "$T/b.apk"
"$B/apksigner" sign --ks "$K" --ks-pass pass:prueba --out "$SAL" "$T/b.apk"; rm -rf "$SAL.idsig" "$T"; ls -la "$SAL"
