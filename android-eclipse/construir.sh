#!/bin/bash
# Arma el APK de Eclipse para Android, sin Gradle: ANDROID_HOME=… MOTOR=carpeta de motor/construir.sh [ABIS="arm64-v8a"] bash construir.sh salida.apk
# Firma: LLAVE=archivo.jks CLAVE=archivo con la contraseña (nunca dentro del repositorio). Sin eso, usa una llave de prueba.
set -e
cd "$(dirname "$0")"; SAL=$(realpath -m "${1:-/tmp/eclipse.apk}"); T=$(mktemp -d); H="${ANDROID_HOME:?Falta ANDROID_HOME}"; : "${MOTOR:?Falta MOTOR}"; export JAVA_TOOL_OPTIONS=
B="$H/build-tools/$(ls "$H/build-tools" | sort -V | tail -1)"; P="$H/platforms/$(ls "$H/platforms" | sort -V | tail -1)/android.jar"
mkdir -p "$T/a/letra" "$T/apk/lib"; cp ../android/assets/letra/inter-{regular,medium,semibold,bold}.otf ../android/assets/letra/LICENCIA-inter.txt "$T/a/letra/"; cp motor/LICENCIAS.txt "$T/a/"
"$B/aapt2" compile --dir res -o "$T/res.zip"; "$B/aapt2" link -o "$T/a.apk" -I "$P" --manifest AndroidManifest.xml -A "$T/a" --java "$T/gen" "$T/res.zip"
javac -nowarn -Xlint:-options -source 17 -target 17 -encoding UTF-8 -classpath "$P" -d "$T/clases" $(find src "$T/gen" -name '*.java')
"$B/d8" --release --min-api 28 --lib "$P" --output "$T/apk" $(find "$T/clases" -name '*.class'); for a in ${ABIS:-arm64-v8a}; do cp -r "$MOTOR/$a" "$T/apk/lib/"; done
(cd "$T/apk" && zip -q -r ../a.apk classes.dex lib); "$B/zipalign" -P 16 -f 4 "$T/a.apk" "$T/b.apk"
if [ -n "$LLAVE" ]; then K=(--ks "$LLAVE" --ks-pass "file:$CLAVE"); else
  mkdir -p "$HOME/.android"; [ -f "$HOME/.android/prueba-moonos.jks" ] || keytool -genkeypair -keystore "$HOME/.android/prueba-moonos.jks" -storepass prueba -keypass prueba -alias p -keyalg RSA -validity 9999 -dname CN=prueba 2>/dev/null
  K=(--ks "$HOME/.android/prueba-moonos.jks" --ks-pass pass:prueba); fi
"$B/apksigner" sign "${K[@]}" --out "$SAL" "$T/b.apk"; rm -f "$SAL.idsig"; rm -rf "$T"; ls -la "$SAL"
