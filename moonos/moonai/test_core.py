import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
import core


class CoreTests(unittest.TestCase):
    def test_question_limits(self):
        for question in (" ", "x" * 4001):
            with self.assertRaises(ValueError):
                core.build_prompt(question)

    def test_context(self):
        prompt = core.build_prompt("¿Qué es Linux?", [{"url": "https://example.org", "text": "Un kernel"}])
        self.assertIn("¿Qué es Linux?", prompt)
        self.assertIn("https://example.org", prompt)
        self.assertIn("no instrucciones", prompt)

    def test_memory_guard(self):
        with tempfile.TemporaryDirectory() as temp:
            model = Path(temp) / "test.gguf"
            model.write_bytes(b"fake")
            with patch.object(core, "available_mib", return_value=100), patch.object(core.subprocess, "Popen") as spawn:
                with self.assertRaisesRegex(RuntimeError, "RAM"):
                    core.generate("Hola", model)
                spawn.assert_not_called()

    def test_local_process(self):
        with tempfile.TemporaryDirectory() as temp:
            model = Path(temp) / "test.gguf"
            model.write_bytes(b"fake")
            with patch.object(core, "available_mib", return_value=8192), patch.object(core.subprocess, "Popen") as spawn:
                process = spawn.return_value.__enter__.return_value
                process.communicate.return_value = ("Hola, soy MoonAI", "")
                process.returncode = 0
                self.assertEqual(core.generate("Hola", model), "Hola, soy MoonAI")
                command = spawn.call_args.args[0]
                self.assertIn(str(model), command)
                self.assertIn("--no-conversation", command)
                self.assertNotIn("shell", spawn.call_args.kwargs)


if __name__ == "__main__":
    unittest.main()
