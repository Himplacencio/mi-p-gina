#!/bin/bash
# Baja bundletool (la herramienta de Google que arma el .aab de la Play Store) con lo que necesita, y dice la ruta para BUNDLETOOL:
#   export BUNDLETOOL="$(bash android/herramientas/bundletool.sh carpeta)"
set -e; D=$(realpath -m "${1:?Falta la carpeta}"); mkdir -p "$D"; cat > "$D/pom.xml" <<'X'
<project xmlns="http://maven.apache.org/POM/4.0.0"><modelVersion>4.0.0</modelVersion><groupId>org.moonos</groupId><artifactId>bundletool</artifactId><version>1</version>
<repositories><repository><id>google</id><url>https://dl.google.com/dl/android/maven2</url></repository></repositories>
<dependencies><dependency><groupId>com.android.tools.build</groupId><artifactId>bundletool</artifactId><version>1.18.1</version></dependency></dependencies></project>
X
mvn -q -B -f "$D/pom.xml" dependency:copy-dependencies -DincludeScope=runtime -DoutputDirectory="$D/jar" >&2; echo "$D/jar/*"
