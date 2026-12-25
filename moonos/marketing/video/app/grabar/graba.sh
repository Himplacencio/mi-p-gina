#!/bin/bash
# TRABAJO=<carpeta> ICONOS=<carpeta> bash graba.sh clip=dock sal=/tmp/x [fondo=dunas] [escala=1] [region=x,y,ancho,alto] [ladoicono=228] [fotos=0]      Dibuja un clip de la app cuadro por cuadro.
R=${TRABAJO:?}; D=(); for a in "$@"; do D+=("-D$a"); done; export JAVA_TOOL_OPTIONS=; unset _JAVA_OPTIONS
exec java -Xmx3g "${D[@]}" -Diconos="${ICONOS:?}" -Drobolectric.offline=true -Drobolectric.dependency.dir="$R/sdk" -Drobolectric.logging=stderr --add-opens java.base/java.lang=ALL-UNNAMED --add-opens java.base/java.util=ALL-UNNAMED -cp "$R/clases:$R/rec:$(ls "$R"/lib/*.jar | tr '\n' ':'):$ANDROID_HOME/platforms/android-36/android.jar" org.junit.runner.JUnitCore com.moonoslinux.inicio.Graba
