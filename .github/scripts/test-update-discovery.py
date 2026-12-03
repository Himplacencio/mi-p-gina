"""Test update discovery without network, GUI, or package operations."""
import ast
import re
import shutil
import subprocess
from pathlib import Path
from unittest.mock import patch

source = Path("moonos/profile/airootfs/usr/local/bin/moonos-actualizar")
tree = ast.parse(source.read_text())
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "buscar")
ns = dict(DRY=False, re=re, shutil=shutil, subprocess=subprocess)
exec(compile(ast.Module(body=[fn], type_ignores=[]), str(source), "exec"), ns)
buscar = ns["buscar"]

def run_case(system_code=2, app_code=0, system_out="", app_out="", timeout=False, missing=None):
    def fake_run(cmd, **kwargs):
        if cmd[0] == "checkupdates" and timeout:
            raise subprocess.TimeoutExpired(cmd, kwargs["timeout"])
        code, out = (system_code, system_out) if cmd[0] == "checkupdates" else (app_code, app_out)
        result = subprocess.CompletedProcess(cmd, code, out, "")
        if kwargs.get("check"):
            result.check_returncode()
        return result
    with patch("shutil.which", side_effect=lambda name: None if name == missing else "/fake/" + name):
        with patch("subprocess.run", side_effect=fake_run):
            return buscar()

assert run_case() == ([], [], [])
assert run_case(system_code=1) == ([], [], ["sistema"])
assert run_case(app_code=1) == ([], [], ["apps"])
assert run_case(timeout=True) == ([], [], ["sistema"])
assert run_case(missing="checkupdates") == ([], [], ["sistema"])
assert run_case(missing="flatpak") == ([], [], ["apps"])
assert run_case(system_code=0, system_out="mesa 1 -> 2\n", app_out="com.example.App\n") == (
    [("mesa", "1", "2")], [("com.example.App", "", "")], [])
assert run_case(system_code=1, app_code=1) == ([], [], ["sistema", "apps"])
ns["DRY"] = True
assert len(buscar()) == 3 and buscar()[2] == []
print("PASS: 9 isolated update discovery cases")
