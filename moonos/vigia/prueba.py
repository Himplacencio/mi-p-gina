#!/usr/bin/env python3
"""Compara moonos-vigia con las reglas de moonos-tiempo en miles de casos al azar: prueba.py <moonos-vigia> <moonos-tiempo>
Después cuenta de verdad unos segundos y mira lo que anotó."""
import importlib.machinery, importlib.util, json, os, random, shutil, signal, subprocess, sys, tempfile, time
VIGIA, TIEMPO = map(os.path.abspath, sys.argv[1:3])
c = importlib.machinery.SourceFileLoader("tiempo", TIEMPO); m = importlib.util.module_from_spec(importlib.util.spec_from_loader("tiempo", c)); sys.dont_write_bytecode = True; c.exec_module(m)
R = random.Random(7)
IDS = ["firefox", "org.kde.dolphin", "com.visualstudio.code", "mi-app", "code", "juego_ñandú", "a+b", "steam", "x"]
PROG = ["firefox", "dolphin", "python3", "python3.13", "python", "pythonista", "bash", "wine64-preloader", "wine", "java", "node", "code", "a.py", "A.AppImage", "AppRun", "node2"]
RUTA = ["/usr/bin/", "/usr/lib/firefox/", "/home/x/", "/tmp/.mount_abc/usr/bin/", "", "./"]
def prog(): return R.choice(RUTA) + R.choice(PROG)
def unidad():
    i = R.choice(IDS); i = R.choice([i, m.unidad(i)]); a = R.choice(["", "flatpak-", "x-y-", "a@b-", "KDE-", "gnome"]); f = R.choice(["@1234.service", "-1234.scope", "@.service", "-.scope", "-12-3.scope", ".service", "-1234.slice", "@a-b.service", "", "-uuid.service"])
    s = "0::/user.slice/user-1000.slice/user@1000.service/app.slice/" + R.choice(["app-", "app-", "app-", "xapp-", "app"]) + a + i + f
    return R.choice([s, s + "/algo.scope", "1:name=systemd:/a/app-code-1.scope\n" + s, s]) + R.choice(["\n", ""])
def app():
    a = {"id": "x", "nombre": "x", "icono": "", "desktop": R.choice(["", *IDS]), "exes": [], "steam": R.choice(["", "", "", "", "570"])}
    if R.random() < .7: a["exes"] = R.choices([prog(), prog(), R.choice(PROG)], k=R.randint(1, 3))
    if R.random() < .2: a["archivo"] = "/home/x/A.AppImage"
    return a
casos = [(app(), {"pid": 1 << 30, "argv": R.choice([[], ["reaper", "SteamLaunch", R.choice(["AppId=570", "AppId=5701"]), "--"]]) or [prog() for _ in range(R.randint(1, 3))], "exe": R.choice(["", prog(), prog(), prog()]), "cgroup": unidad()}) for _ in range(60000)]
r = subprocess.run([VIGIA, "coincide"], input="".join(json.dumps({"app": a, "p": p}) + "\n" for a, p in casos), capture_output=True, text=True).stdout.split()
mal = [(a, p, x) for (a, p), x in zip(casos, r) if bool(m.coincide(a, p)) != (x == "1")]
print(len(r), "casos,", r.count("1"), "reconocidos,", len(mal), "distintos"); [print(x) for x in mal[:5]]
assert len(r) == len(casos) and r.count("1") > 3000 and not mal
# contar de verdad: una app conocida por su ruta, otra por el script que corre Python, un juego de Steam, un AppImage y una que no está abierta
with tempfile.TemporaryDirectory() as t:
    g = t + "/con espacio.py"; open(g, "w").write("import time; time.sleep(60)")
    apps = [{"id": "a:sleep", "exes": ["sleep"], "steam": ""}, {"id": "a:script", "exes": [g], "steam": ""}, {"id": "a:juego", "exes": [], "steam": "570"}, {"id": "a:nada", "exes": ["no-esta"], "steam": ""}]
    h = [subprocess.Popen(["sleep", "60"]), subprocess.Popen([sys.executable, g]), subprocess.Popen(["bash", "-c", "read -t 60 x < <(sleep 60)", "reaper", "AppId=570"])]
    try:
        for q in ([VIGIA, "tiempo"],):
            d = tempfile.mkdtemp(dir=t); json.dump({"apps": apps, "pausado": False}, open(d + "/apps.json", "w")); json.dump({"vieja": {"2020-01-01": 12.5}, "a:sleep": {"2020-01-01": 3}}, open(d + "/uso.json", "w")); e = dict(os.environ, MOONOS_TIEMPO_DIR=d, MOONOS_TIEMPO_CADA="6")
            a = subprocess.Popen(q, env=e); time.sleep(1); b = subprocess.run(q, env=e, timeout=5); assert b.returncode == 0          # el segundo se va solo
            time.sleep(11.8); a.send_signal(signal.SIGTERM); a.wait(3); u = json.load(open(d + "/uso.json")); print(json.dumps(u)); hoy = time.strftime("%Y-%m-%d")
            assert u["vieja"] == {"2020-01-01": 12.5} and u["a:sleep"]["2020-01-01"] == 3 and "a:nada" not in u and all(11.8 <= u[k][hoy] <= 12.4 for k in ("a:sleep", "a:script", "a:juego", "_alguna"))
    finally:
        [x.kill() for x in h]
# «Contar todas»: un menú y un Steam de mentira. Se instala una app a mitad de camino y tiene que aparecer sola.
def desktop(d, i, nombre, orden, mas=""): os.makedirs(d, exist_ok=True); open(f"{d}/{i}.desktop", "w").write(f"[Desktop Entry]\nType=Application\nName={nombre}\nExec={orden}\nIcon={i}\n{mas}")
with tempfile.TemporaryDirectory() as t:
    casa, d = t + "/casa", t + "/datos"; menu, st = casa + "/.local/share/applications", casa + "/.local/share/Steam/steamapps"; os.makedirs(st); os.makedirs(d)
    for n in ("dormilona", "elegida", "quitada", "tardia"): shutil.copy("/bin/bash", f"{t}/{n}")          # sleep no: el de Ubuntu mira con qué nombre lo abren y se cierra
    desktop(menu, "dormilona", "Dormilona", t + "/dormilona 9 %U"); desktop(menu, "otra-dormilona", "Otra que abre lo mismo", t + "/dormilona --otra"); desktop(menu, "quitada", "Quitada", t + "/quitada")
    desktop(menu, "oculta", "Oculta", t + "/dormilona", "NoDisplay=true\n"); desktop(menu, "con-sh", "Con sh", "sh -c 'algo'"); desktop(menu, "moonos-luna", "Luna", "/usr/local/bin/moonos-luna"); desktop(menu, "Juego viejo", "Juego viejo", "steam steam://rungameid/570")
    for n, q in (("570", "Dota 2"), ("730", "Counter-Strike 2"), ("1493710", "Proton Experimental"), ("1628350", "Steam Linux Runtime 3.0 (sniper)")): open(f"{st}/appmanifest_{n}.acf", "w").write(f'"AppState"\n{{\n\t"appid"\t\t"{n}"\n\t"name"\t\t"{q}"\n}}\n')
    e = dict(os.environ, HOME=casa, XDG_DATA_DIRS=t + "/nada", XDG_DATA_HOME=casa + "/.local/share", MOONOS_TIEMPO_DIR=d, MOONOS_TIEMPO_CADA="2", MOONOS_TIEMPO_PROGRAMA=t + "/tiempo"); open(t + "/tiempo", "w").write(f'#!/bin/sh\necho x >> {t}/veces\nexec {sys.executable} -B {TIEMPO} "$@"\n'); os.chmod(t + "/tiempo", 0o755)
    json.dump({"apps": [{"id": "archivo:elegida", "nombre": "Elegida", "exes": [t + "/elegida"], "steam": ""}], "pausado": False, "todas": True, "ocultas": ["desktop:quitada"]}, open(d + "/apps.json", "w"))
    h = [subprocess.Popen([f"{t}/{n}", "-c", "read x; :"], stdin=subprocess.PIPE) for n in ("dormilona", "elegida", "quitada", "tardia")] + [subprocess.Popen(["bash", "-c", "read -t 60 x < <(sleep 60)", "reaper", "AppId=" + n]) for n in ("570", "730", "1493710")]
    try:
        a = subprocess.Popen([VIGIA, "tiempo"], env=e); time.sleep(7); assert all(x.poll() is None for x in h), "una app de la prueba se cerró sola"; cat = {x["id"]: x for x in json.load(open(d + "/catalogo.json"))["apps"]}; u = json.load(open(d + "/uso.json")); a.send_signal(signal.SIGTERM); a.wait(3)
        assert open(t + "/veces").read().count("x") == 1, "pidió el catálogo de más"
        assert set(cat) == {"desktop:dormilona", "desktop:otra-dormilona", "desktop:quitada", "desktop:con-sh", "desktop:Juego viejo", "steam:730"}, set(cat)
        assert set(u) == {"_alguna", "archivo:elegida", "desktop:dormilona", "desktop:Juego viejo", "steam:730"}, u
        assert max(sum(v.values()) for v in u.values()) - min(sum(v.values()) for v in u.values()) < .5 and sum(u["_alguna"].values()) < 9          # el total no suma dos veces
        time.sleep(1.1); desktop(menu, "tardia", "Tardía", t + "/tardia"); os.remove(menu + "/dormilona.desktop"); a = subprocess.Popen([VIGIA, "tiempo"], env=e); time.sleep(5); a.send_signal(signal.SIGTERM); a.wait(3); u2 = json.load(open(d + "/uso.json"))
        assert "desktop:tardia" in u2 and u2["desktop:dormilona"] == u["desktop:dormilona"] and open(t + "/veces").read().count("x") == 2, u2
        r = subprocess.run([sys.executable, "-B", TIEMPO, "--resumen"], env=e, capture_output=True, text=True).stdout; print(r); assert all(x in r for x in ("Dormilona", "Tardía", "Counter-Strike 2", "Elegida", "Juego viejo")) and "Quitada" not in r
    finally:
        [x.kill() for x in h]
print("El contador en Rust reconoce las mismas apps que «Tiempo de uso» y anota bien")
