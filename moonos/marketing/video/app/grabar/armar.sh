#!/bin/bash
# bash armar.sh <carpeta android> <carpeta de trabajo>      Compila la app de verdad, con un reloj que avanza cuando se le pide, para dibujarla sin celular.
# Las piezas (Robolectric, el «Android» para computador) se bajan de Maven a la carpeta de trabajo.
set -e
AQUI=$(cd "$(dirname "$0")"; pwd); A=$(cd "${1:?carpeta android}"; pwd); mkdir -p "${2:?carpeta de trabajo}"; R=$(cd "$2"; pwd); H="${ANDROID_HOME:?}"
if [ ! -d "$R/lib" ]; then
  mkdir -p "$R/lib.tmp" "$R/sdk"; mvn -q -B -f "$AQUI/pom.xml" dependency:copy-dependencies -DoutputDirectory="$R/lib.tmp" -DbuildDirectory="$R/mvn"
  mvn -q -B dependency:copy -Dartifact=org.robolectric:android-all-instrumented:14-robolectric-10818077-i7 -DoutputDirectory="$R/sdk"
  for a in "$R"/lib.tmp/*.aar; do n=$(basename "$a" .aar); mkdir -p "$R/aar/$n"; unzip -qo "$a" classes.jar -d "$R/aar/$n"; mv "$R/aar/$n/classes.jar" "$R/lib.tmp/$(sed -E 's/-[0-9][0-9.]*$//' <<< "$n").jar"; done; mv "$R/lib.tmp" "$R/lib"
fi
export JAVA_TOOL_OPTIONS=; unset _JAVA_OPTIONS; B="$H/build-tools/$(ls "$H/build-tools" | sort -V | tail -1)"; P="$H/platforms/android-36/android.jar"
rm -rf "$R/fuente" "$R/clases" "$R/rec"; mkdir -p "$R/fuente" "$R/clases" "$R/rec/com/android/tools"; cp -r "$A/src" "$R/fuente/"; cp -r "$A/ediciones/basica/src/." "$R/fuente/src/"; cp "$AQUI"/*.java "$R/fuente/src/com/moonoslinux/inicio/"
# el reloj propio en lugar del de Android: así cada cuadro sale parejo aunque dibujarlo demore
find "$R/fuente/src" -name '*.java' ! -name Reloj.java ! -name Graba.java -print0 | xargs -0 sed -i -E 's/(android\.view\.)?Choreographer\.getInstance\(\)/Reloj.yo()/g; s/(android\.os\.)?SystemClock\.uptimeMillis\(\)/Reloj.ms()/g; s/System\.currentTimeMillis\(\)/Reloj.ahora()/g; s/new (java\.util\.)?Date\(\)/new java.util.Date(Reloj.ahora())/g; s/(java\.util\.)?Calendar\.getInstance\(\)/Reloj.cal()/g; s/(android\.os\.)?SystemClock\.elapsedRealtime\(\)/(7L * 3600000 + 24 * 60000)/g; s/ValueAnimator\.areAnimatorsEnabled\(\)/true/g; s/Bitmap\.Config\.HARDWARE/Bitmap.Config.ARGB_8888/g'
"$B/aapt2" compile --dir "$A/res" -o "$R/rec/res.zip"; "$B/aapt2" link -o "$R/rec/a.apk" -I "$P" --manifest "$A/AndroidManifest.xml" -A "$A/assets" --java "$R/fuente/gen" --auto-add-overlay "$R/rec/res.zip"
printf 'android_merged_assets=%s\nandroid_merged_manifest=%s\nandroid_resource_apk=%s\nandroid_custom_package=com.moonoslinux.inicio\n' "$A/assets" "$A/AndroidManifest.xml" "$R/rec/a.apk" > "$R/rec/com/android/tools/test_config.properties"
javac -nowarn -Xlint:-options -source 17 -target 17 -encoding UTF-8 -classpath "$P:$(ls "$R"/lib/*.jar | tr '\n' ':')" -d "$R/clases" $(find "$R/fuente/src" "$R/fuente/gen" -name '*.java') 2>&1 | grep -v "^Note" || true
test -f "$R/clases/com/moonoslinux/inicio/Graba.class" && echo "app compilada: $(ls "$R/clases/com/moonoslinux/inicio" | wc -l) clases"
