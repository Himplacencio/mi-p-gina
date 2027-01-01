#!/bin/bash
# armar.sh <godot> <carpeta>: deja listo lo que se publica en el release «casa-eclipse»: el .pck (lo baja el juego para actualizarse solo), el paquete
# completo (lo baja MoonOS la primera vez) y casa.json, que dice qué versión es y la huella de cada uno. Solo sale de lo que hay en el repositorio: sin voz.
set -euo pipefail
g="$1"; mkdir -p "$2"; sale="$(cd "$2" && pwd)"; aqui="$(cd "$(dirname "$0")" && pwd)"; t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
v=$(sed -n 's/^const VERSION := \([0-9]*\)$/\1/p' "$aqui/actualiza.gd"); n=$(sed -n 's/^const NOMBRE := "\(.*\)"$/\1/p' "$aqui/actualiza.gd")
m=$("$g" --version | grep -oE '^[0-9]+\.[0-9]+'); mkdir "$t/j"
"$g" --headless --path "$aqui" --import >/dev/null 2>&1 || true
"$g" --headless --path "$aqui" --export-release Linux "$t/j/casa-de-eclipse" >"$t/sale.txt" 2>&1 || { cat "$t/sale.txt"; exit 1; }
[ -s "$t/j/casa-de-eclipse" ] && [ -s "$t/j/casa-de-eclipse.pck" ] || { cat "$t/sale.txt"; exit 1; }
cat > "$t/licencia.gd" <<'G'
extends SceneTree
func _init() -> void:
	var f := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	f.store_string("La casa de Eclipse es parte de MoonOS. Licencia: GPL-3.0 o posterior.\nCódigo: https://github.com/Himplacencio/mi-p-gina/tree/main/casa-eclipse\n\nEstá hecha con Godot Engine (https://godotengine.org), que trae esta licencia:\n\n" + Engine.get_license_text() + "\n\nPartes de otros dentro de Godot:\n\n")
	for c in Engine.get_copyright_info():
		f.store_string("- " + str(c.name) + "\n")
		for p in c.parts:
			f.store_string("    " + "\n    ".join(p.copyright) + "\n    Licencia: " + str(p.license) + "\n")
	var l := Engine.get_license_info()
	for k in l:
		f.store_string("\n=== " + str(k) + " ===\n" + str(l[k]) + "\n")
	f.close()
	quit()
G
"$g" --headless -s "$t/licencia.gd" -- "$t/j/LICENCIAS.txt" >/dev/null 2>&1; [ -s "$t/j/LICENCIAS.txt" ]
cp "$t/j/casa-de-eclipse.pck" "$sale/casa-$v.pck"
p="casa-de-eclipse-$v.tar.xz"; tar -C "$t/j" --owner=0 --group=0 --mtime=@0 -cf - casa-de-eclipse casa-de-eclipse.pck LICENCIAS.txt | xz -6 -T0 > "$sale/$p"
h(){ sha256sum < "$1" | cut -d' ' -f1; }
printf '{"version": %s, "nombre": "%s", "godot": "%s", "sha256": "%s", "programa": {"archivo": "%s", "sha256": "%s", "peso": %s, "motor": "%s"}}\n' \
  "$v" "$n" "$m" "$(h "$sale/casa-$v.pck")" "$p" "$(h "$sale/$p")" "$(stat -c %s "$sale/$p")" "$(h "$t/j/casa-de-eclipse")" > "$sale/casa.json"
cat "$sale/casa.json"; ls -l "$sale"
