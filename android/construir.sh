#!/bin/bash
# Arma el APK de MoonOS para Android, sin Gradle ni librerías: solo el SDK de Android y Java.
#   ANDROID_HOME=… bash construir.sh [salida.apk o .aab]
# EDICION=completa agrega el panel propio y la barra en todas las apps (ediciones/completa). Va aparte porque pide permisos especiales, y
# Google Play Protect no deja instalar desde el navegador las apps que los piden.
# EDICION=tienda es la básica para la Play Store: sin «Buscar actualización» (ahí actualiza Google) y sin nombrar otras marcas. Google la pide en
# formato .aab: se arma con BUNDLETOOL=bundletool.jar (de Google, https://github.com/google/bundletool).
# Firma: LLAVE=archivo.jks CLAVE=archivo con la contraseña (nunca dentro del repositorio). Sin eso, usa una llave de prueba.
set -e
cd "$(dirname "$0")"; SAL=$(realpath -m "${1:-/tmp/moonos-android.apk}"); T=$(mktemp -d); H="${ANDROID_HOME:?Falta ANDROID_HOME}"
B="$H/build-tools/$(ls "$H/build-tools" | sort -V | tail -1)"; P="$H/platforms/$(ls "$H/platforms" | sort -V | tail -1)/android.jar"; export JAVA_TOOL_OPTIONS=
ED="${EDICION:-basica}"; E="ediciones/${ED/tienda/basica}"; cp -r "$E/src" "$T/edicion"; [ "$ED" = tienda ] && sed -i 's/TIENDA = false/TIENDA = true/' "$T/edicion/com/moonoslinux/inicio/Sistema.java"
cp AndroidManifest.xml "$T/AndroidManifest.xml"; "$B/aapt2" compile --dir res -o "$T/res.zip"; R=("$T/res.zip")
if [ -d "$E/res" ]; then "$B/aapt2" compile --dir "$E/res" -o "$T/res2.zip"; R+=("$T/res2.zip"); fi
# en la completa, Android 10 o más nuevo solo deja prender y apagar el Wi-Fi y el Bluetooth a las apps hechas para Android 9
[ -f "$E/permisos.xml" ] && sed -i -e "/edición: permisos/r $E/permisos.xml" -e "/edición: servicios/r $E/servicios.xml" -e 's/targetSdkVersion="36"/targetSdkVersion="28"/' "$T/AndroidManifest.xml"
F=(); [[ "$SAL" == *.aab ]] && F=(--proto-format); "$B/aapt2" link "${F[@]}" -o "$T/a.apk" -I "$P" --manifest "$T/AndroidManifest.xml" -A assets --java "$T/gen" --auto-add-overlay "${R[@]}" -0 jpg
javac -nowarn -Xlint:-options -source 17 -target 17 -encoding UTF-8 -classpath "$P" -d "$T/clases" $(find src "$T/edicion" "$T/gen" -name '*.java')
"$B/d8" --release --min-api 26 --lib "$P" --output "$T" $(find "$T/clases" -name '*.class')
if [[ "$SAL" == *.aab ]]; then          # el paquete de la Play Store: las mismas piezas, ordenadas como pide Google
  mkdir "$T/m"; (cd "$T/m" && unzip -q ../a.apk && mkdir manifest dex && mv AndroidManifest.xml manifest/ && mv ../classes.dex dex/ && zip -q -r ../base.zip .)
  echo '{"compression":{"uncompressedGlob":["**.jpg"]}}' > "$T/ajustes.json"; rm -f "$SAL"; java -cp "${BUNDLETOOL:?Falta BUNDLETOOL}" com.android.tools.build.bundletool.BundleToolMain build-bundle --modules="$T/base.zip" --config="$T/ajustes.json" --output="$SAL"
  if [ -n "$LLAVE" ]; then jarsigner -sigalg SHA256withRSA -digestalg SHA-256 -keystore "$LLAVE" -storepass:file "$CLAVE" "$SAL" "$(keytool -list -keystore "$LLAVE" -storepass:file "$CLAVE" 2>/dev/null | grep -m1 PrivateKeyEntry | cut -d, -f1)" >/dev/null; fi
  rm -rf "$T"; ls -la "$SAL"; exit; fi
(cd "$T" && zip -q -j a.apk classes.dex); "$B/zipalign" -p -f 4 "$T/a.apk" "$T/b.apk"
if [ -n "$LLAVE" ]; then K=(--ks "$LLAVE" --ks-pass "file:$CLAVE"); else
  [ -f "$HOME/.android/prueba-moonos.jks" ] || keytool -genkeypair -keystore "$HOME/.android/prueba-moonos.jks" -storepass prueba -keypass prueba -alias p -keyalg RSA -validity 9999 -dname CN=prueba 2>/dev/null
  K=(--ks "$HOME/.android/prueba-moonos.jks" --ks-pass pass:prueba); fi
"$B/apksigner" sign "${K[@]}" --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true --out "$SAL" "$T/b.apk"; rm -f "$SAL.idsig"; rm -rf "$T"; ls -la "$SAL"
