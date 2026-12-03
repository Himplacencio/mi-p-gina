"""Test Turbo restoration logic without running Qt or changing system settings."""
import ast
import pathlib
import unittest

SOURCE = pathlib.Path(__file__).resolve().parents[2] / "moonos/profile/airootfs/usr/local/bin/moonos-turbo"
tree = ast.parse(SOURCE.read_text())
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("capturar_ajuste", "restaurar_ajustes")]

class TurboTest(unittest.TestCase):
    def setUp(self):
        self.values = {}
        self.executed = []
        self.scope = {"DRY": False, "consultar": lambda args: self.values.get(tuple(args)),
                      "correr": lambda args: self.executed.extend(args) or True,
                      "guardar_estado": lambda e: True}
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SOURCE), "exec"), self.scope)

    def test_power_profile(self):
        self.values[("powerprofilesctl", "get")] = "power-saver"
        self.assertEqual(self.scope["capturar_ajuste"](("energia",)), [["powerprofilesctl", "set", "power-saver"]])

    def test_disabled_services_not_enabled(self):
        self.assertIsNone(self.scope["capturar_ajuste"](("actualizaciones",)))
        self.values[("balooctl6", "status")] = "Indexing state: Suspended"
        self.assertIsNone(self.scope["capturar_ajuste"](("indexador",)))
        self.values[("bluetoothctl", "show")] = "Powered: no"
        self.assertIsNone(self.scope["capturar_ajuste"](("bluetooth",)))

    def test_config_restoration(self):
        base = ["--file", "kwinrc", "--group", "Plugins", "--key", "blurEnabled"]
        key = tuple(["kreadconfig6", *base, "--default", "__MOONOS_CONFIG_NOT_SET_31B6__"])
        a = ("desenfoque", 2, "", "", [["kwriteconfig6", *base, "false"]], [])
        self.values[key] = "false"
        self.assertEqual(self.scope["capturar_ajuste"](a), [["kwriteconfig6", *base, "false"]])
        self.values[key] = "__MOONOS_CONFIG_NOT_SET_31B6__"
        self.assertEqual(self.scope["capturar_ajuste"](a), [["kwriteconfig6", *base, "--delete"]])

    def test_restore_reverse_order(self):
        self.scope["AJUSTES"] = [("a",), ("b",)]
        state = {"activos": ["a", "b"], "inversos": {"a": [["undo-a"]], "b": [["undo-b"]]}}
        self.assertTrue(self.scope["restaurar_ajustes"](state))
        self.assertEqual(self.executed, [["undo-b"], ["undo-a"]])
        self.assertEqual(state["activos"], [])

    def test_failed_restore_kept(self):
        self.scope["AJUSTES"] = [("a",)]
        self.scope["correr"] = lambda args: False
        state = {"activos": ["a"], "inversos": {"a": [["undo-a"]]}}
        self.assertFalse(self.scope["restaurar_ajustes"](state))
        self.assertIn("a", state["inversos"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
