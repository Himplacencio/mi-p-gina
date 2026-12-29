# Lo que comparten los estilos de MoonOS (moonos-estilo, moonos-estilo-mac, -noche y -fluido). Se usa con «source».
conf="${XDG_CONFIG_HOME:-$HOME/.config}"
kw() { kwriteconfig6 "$@" >/dev/null 2>&1 || true; }

# Un cambio a la vez. Al ir probando opciones rápido, dos cambios corrían juntos y el escritorio quedaba a medias (los colores
# de uno, el dock del otro). Cada uno espera su turno y, si mientras tanto se volvió a tocar la misma opción, vale la última.
turno() {   # $1 = de qué opción es el cambio
    local dir="${XDG_RUNTIME_DIR:-/tmp}/moonos-estilos-$UID" yo="$BASHPID-$RANDOM"
    mkdir -p "$dir" 2>/dev/null || return 0
    printf '%s' "$yo" > "$dir/$1.$yo" && mv -f "$dir/$1.$yo" "$dir/$1"
    exec 9>"$dir/turno" || return 0
    flock -w 60 9
    [[ "$(cat "$dir/$1" 2>/dev/null)" == "$yo" ]] || exit 0
}

js() {   # corre un script de Plasma y muestra lo que imprima
    busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s "$1" 2>/dev/null \
        || qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$1" 2>/dev/null || true
}
fondo_de() {   # el fondo de ahora (se le pregunta a Plasma: su archivo se guarda unos segundos después)
    js "var d = desktops()[0]; if (d && d.wallpaperPlugin == 'org.kde.image') {
        d.currentConfigGroup = ['Wallpaper', 'org.kde.image', 'General']; print('[' + d.readConfig('Image', '') + ']'); }" \
        | sed -n 's/^[^[]*\[\([^]]*\)\].*$/\1/p' | head -1
}
fondo() {   # $1 = carpeta del fondo o archivo de imagen
    js "var ds = desktops(); for (var i = 0; i < ds.length; i++) { var d = ds[i];
        d.wallpaperPlugin = 'org.kde.image'; d.currentConfigGroup = ['Wallpaper', 'org.kde.image', 'General'];
        d.writeConfig('Image', 'file://$1'); }" >/dev/null
}
dock_gris() {   # $1 = true o false: íconos del dock en gris (Estilo Noche)
    js "panels().forEach(function (p) { p.widgets('org.moonos.dock').forEach(function (w) {
        w.currentConfigGroup = ['General']; w.writeConfig('monocromo', $1); }); });" >/dev/null
}
pildoras() {   # $1 = true o false: RAM y temperatura en la barra (Estilo fluido)
    js "panels().forEach(function (p) { p.widgets('org.moonos.control').forEach(function (w) {
        w.currentConfigGroup = ['General']; w.writeConfig('pildoras', $1); }); });" >/dev/null
}

# Efectos de las ventanas. KWin lee el archivo recién al iniciar sesión («reconfigure» no los enciende ni los apaga), así que
# además se le pide en el momento.
efecto() {   # $1 = nombre, $2 = true | false | igual (como viene de fábrica); $3 = si queda cargado ahora
    if [[ "$2" == igual ]]; then kw --file kwinrc --group Plugins --key "$1Enabled" --delete
    else kw --file kwinrc --group Plugins --key "$1Enabled" "$2"; fi
    local orden=unloadEffect; [[ "$3" == si ]] && orden=loadEffect
    busctl --user call org.kde.KWin /Effects org.kde.kwin.Effects "$orden" s "$1" >/dev/null 2>&1 || true
}

colores_oscuros() {   # los colores de MoonOS que corresponden: los del Estilo Noche si está puesto
    local c=MoonOS; [[ -e "$conf/moonos-estilo-noche" ]] && c=MoonOSNoche
    plasma-apply-colorscheme "$c" >/dev/null 2>&1 || true
}
bordes() {   # $1 = WhiteSur o WhiteSur-dark: solo si las ventanas usan los botones del Estilo macOS
    [[ "$(kreadconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme 2>/dev/null)" == __aurorae__svg__WhiteSur* \
       && -d "/usr/share/aurorae/themes/$1" ]] || return 0
    kw --file kwinrc --group org.kde.kdecoration2 --key theme "__aurorae__svg__$1"
    qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
}
# Tema claro: guarda qué íconos había (los de MoonOS son para fondo oscuro) para devolverlos al volver al oscuro
claro="$conf/moonos-tema-claro"
salir_del_claro() {
    [[ -e "$claro" ]] || return 0
    iconos "$(sed -n 's/^iconos=//p' "$claro" | grep . || echo breeze-dark)"; bordes WhiteSur-dark; rm -f "$claro"
}

# Tema de íconos. Plasma cambia algunos íconos en el momento y otros recién al volver a entrar: el dock quedaba con los dos
# temas mezclados. Se le avisa al dock, y la papelera (que es de KDE) se vuelve a poner si es lo último de la barra.
iconos() {   # $1 = nombre del tema
    local antes; antes="$(kreadconfig6 --file kdeglobals --group Icons --key Theme 2>/dev/null)"
    [[ "$antes" == "$1" ]] && return 0
    if [[ -x /usr/lib/plasma-changeicons ]]; then /usr/lib/plasma-changeicons "$1" >/dev/null 2>&1 || true
    else kw --file kdeglobals --group Icons --key Theme "$1"; fi
    js "panels().forEach(function (p) {
        p.widgets('org.moonos.dock').forEach(function (w) { w.currentConfigGroup = ['General']; w.writeConfig('iconos', '$1'); });
        if (!p.widgets('org.moonos.dock').length) return;
        p.widgets('org.kde.plasma.kickerdash').forEach(function (w) { w.currentConfigGroup = ['General'];
            if (w.readConfig('icon', '') == 'view-app-grid') { w.writeConfig('icon', 'moonos-launchpad'); w.reloadConfig(); } });
        var todos = p.widgets(), ultimo = todos[todos.length - 1];
        if (ultimo && ultimo.type == 'org.kde.plasma.trash') { ultimo.remove(); p.addWidget('org.kde.plasma.trash'); }
    });" >/dev/null
}
