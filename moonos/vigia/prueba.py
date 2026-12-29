#!/usr/bin/env python3
"""Compara moonos-vigia con las reglas de moonos-tiempo en miles de casos al azar: prueba.py <moonos-vigia> <moonos-tiempo>
Después cuenta de verdad unos segundos y mira lo que anotó."""
import importlib.machinery, importlib.util, json, os, random, signal, subprocess, sys, tempfile, time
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
print("El contador en Rust reconoce las mismas apps que «Tiempo de uso» y anota bien")
