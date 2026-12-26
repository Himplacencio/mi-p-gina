#!/bin/bash
# Arma el APK de MoonOS Móvil, sin Gradle ni librerías: ANDROID_HOME=… bash construir.sh [salida.apk]
# El escritorio, el dock, la isla, los fondos y el centro de control son los mismos archivos del launcher (../android): un arreglo ahí sirve para las dos apps.
# Firma: LLAVE=archivo.jks CLAVE=archivo con la contraseña (nunca dentro del repositorio). Sin eso, usa una llave de prueba.
set -e
cd "$(dirname "$0")"; SAL=$(realpath -m "${1:-/tmp/moonos-movil.apk}"); T=$(mktemp -d); H="${ANDROID_HOME:?Falta ANDROID_HOME}"; L=../android; export JAVA_TOOL_OPTIONS=
B="$H/build-tools/$(ls "$H/build-tools" | sort -V | tail -1)"; P="$H/platforms/$(ls "$H/platforms" | sort -V | tail -1)/android.jar"
mapfile -t DEL_LAUNCHER < <(sed "s|^|$L/src/com/moonoslinux/inicio/|;s|\$|.java|" compartidos.txt)
"$B/aapt2" compile --dir "$L/res" -o "$T/res.zip"; "$B/aapt2" compile --dir res -o "$T/res2.zip"
"$B/aapt2" link -o "$T/a.apk" -I "$P" --manifest AndroidManifest.xml -A "$L/assets" --java "$T/gen" --custom-package com.moonoslinux.inicio --auto-add-overlay "$T/res.zip" -R "$T/res2.zip" -0 jpg
javac -nowarn -Xlint:-options -source 17 -target 17 -encoding UTF-8 -classpath "$P" -d "$T/clases" "${DEL_LAUNCHER[@]}" $(find src "$T/gen" -name '*.java')
"$B/d8" --release --min-api 26 --lib "$P" --output "$T" $(find "$T/clases" -name '*.class')
(cd "$T" && zip -q -j a.apk classes.dex); "$B/zipalign" -p -f 4 "$T/a.apk" "$T/b.apk"
if [ -n "$LLAVE" ]; then K=(--ks "$LLAVE" --ks-pass "file:$CLAVE"); else
  mkdir -p "$HOME/.android"; [ -f "$HOME/.android/prueba-moonos.jks" ] || keytool -genkeypair -keystore "$HOME/.android/prueba-moonos.jks" -storepass prueba -keypass prueba -alias p -keyalg RSA -validity 9999 -dname CN=prueba 2>/dev/null
  K=(--ks "$HOME/.android/prueba-moonos.jks" --ks-pass pass:prueba); fi
"$B/apksigner" sign "${K[@]}" --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true --out "$SAL" "$T/b.apk"; rm -f "$SAL.idsig"; rm -rf "$T"; ls -la "$SAL"
