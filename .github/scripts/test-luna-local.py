"""Headless tests for Luna's command and PCM filter logic. Never executes commands."""
import ast
import json
import math
import os
import pathlib
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
LUNA = ROOT / "moonos/profile/airootfs/usr/local/bin/moonos-luna"

class LunaTests(unittest.TestCase):
    def action(self, phrase):
        with tempfile.TemporaryDirectory() as d:
            env = dict(os.environ, XDG_CONFIG_HOME=d, XDG_DATA_HOME=d, HOME=d)
            p = subprocess.run([sys.executable, str(LUNA), "--probar", phrase],
                               env=env, text=True, capture_output=True, timeout=15, check=True)
            return json.loads(p.stdout)

    def test_negated_commands(self):
        for phrase in ("no reinicies el pc", "no desinstales vlc", "no abras steam", "no limpies la cache"):
            with self.subTest(phrase=phrase):
                action = self.action(phrase)
                self.assertFalse(any(action.get(k) for k in ("run", "term", "abrir", "confirmar")))

    def test_confirmation_required(self):
        for phrase in ("reinicia el computador", "desinstala vlc", "limpia la cache"):
            with self.subTest(phrase=phrase):
                self.assertTrue(self.action(phrase).get("confirmar"))

    def test_cache(self):
        self.assertEqual(self.action("limpia la cache").get("term"), "sudo pacman -Sc")

    def test_performance(self):
        self.assertEqual(self.action("activa modo rendimiento").get("run"), ["/usr/local/bin/moonos-turbo"])

    def test_audio_gate(self):
        tree = ast.parse(LUNA.read_text())
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "filtrar_audio")
        scope = {"math": math}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), str(LUNA), "exec"), scope)
        gate = scope["filtrar_audio"]
        quiet = struct.pack("=1600h", *([100] * 1600))
        loud = struct.pack("=1600h", *([5000] * 1600))
        self.assertEqual(gate(quiet, 60, False)[0], quiet)
        self.assertEqual(gate(quiet, 60, True)[0], bytes(len(quiet)))
        self.assertEqual(gate(loud, 60, True)[0], loud)
        self.assertEqual(gate(quiet, 100, True)[0], quiet)
        self.assertEqual(gate(b"", 60, True), (b"", 0.0))

if __name__ == "__main__":
    unittest.main(verbosity=2)
