import ast
import re
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock


# Load the real handlers without importing Discord or starting the client.
SOURCE = Path(__file__).with_name("bot.py").read_text(encoding="utf-8")
TREE = ast.parse(SOURCE)
BOT = next(
    node for node in TREE.body
    if isinstance(node, ast.ClassDef)
    and any(isinstance(method, ast.AsyncFunctionDef) and method.name == "on_message"
            for method in node.body)
)
METHODS = {"on_message", "slash_ask"}
HANDLERS = ast.Module(
    body=[node for node in BOT.body
          if isinstance(node, ast.AsyncFunctionDef) and node.name in METHODS],
    type_ignores=[],
)
DISCORD = SimpleNamespace(
    Interaction=object,
    HTTPException=type("HTTPException", (Exception,), {}),
    AllowedMentions=SimpleNamespace(none=lambda: "no mentions"),
)
HANDLER_GLOBALS = {"re": re, "discord": DISCORD}
exec(compile(HANDLERS, "bot.py", "exec"), HANDLER_GLOBALS)


class BotMentionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.client = SimpleNamespace(
            user=SimpleNamespace(id=42),
            allowed=lambda guild_id: guild_id == 1,
            answer=AsyncMock(return_value="respuesta"),
        )
        self.send = AsyncMock()

    async def dispatch(self, content, *, raw_mentions=(), bot=False, guild_id=1):
        message = SimpleNamespace(
            guild=SimpleNamespace(id=guild_id),
            author=SimpleNamespace(id=7, bot=bot),
            channel=SimpleNamespace(send=self.send),
            content=content,
            raw_mentions=raw_mentions,
        )
        await HANDLER_GLOBALS["on_message"](self.client, message)

    async def test_leading_mention_and_legacy_format(self):
        for prefix in ("<@42>", "<@!42>"):
            with self.subTest(prefix=prefix):
                self.client.answer.reset_mock()
                self.send.reset_mock()
                await self.dispatch(prefix + "  hola <@42>  ")
                self.client.answer.assert_awaited_once_with(7, "hola <@42>")
                self.send.assert_awaited_once_with("respuesta")

    async def test_ignores_normal_messages_and_automatic_reply_ping(self):
        await self.dispatch("hola")
        await self.dispatch("hola", raw_mentions=[42])
        self.client.answer.assert_not_awaited()
        self.send.assert_not_awaited()

    async def test_ignores_mentions_outside_the_start_and_other_ids(self):
        for content in ("hola <@42>", " <@42> hola", "<@420> hola", "<@99> <@42>"):
            with self.subTest(content=content):
                await self.dispatch(content, raw_mentions=[42])
        self.client.answer.assert_not_awaited()
        self.send.assert_not_awaited()

    async def test_ignores_bots_and_disallowed_guilds(self):
        await self.dispatch("<@42> hola", bot=True)
        await self.dispatch("<@42> hola", guild_id=2)
        self.client.answer.assert_not_awaited()
        self.send.assert_not_awaited()

    async def test_moon_command_registered_and_answers_without_mention(self):
        registration = any(
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Call)
            and isinstance(node.func.func, ast.Attribute)
            and node.func.func.attr == "command"
            and any(kw.arg == "name" and isinstance(kw.value, ast.Constant)
                    and kw.value.value == "moon" for kw in node.func.keywords)
            and any(isinstance(arg, ast.Attribute) and arg.attr == "slash_ask"
                    for arg in node.args)
            for node in ast.walk(BOT)
        )
        self.assertTrue(registration)
        interaction = SimpleNamespace(
            guild_id=1,
            user=SimpleNamespace(id=7),
            response=SimpleNamespace(defer=AsyncMock()),
            followup=SimpleNamespace(send=AsyncMock()),
        )
        await HANDLER_GLOBALS["slash_ask"](self.client, interaction, "hola")
        self.client.answer.assert_awaited_once_with(7, "hola")
        interaction.response.defer.assert_awaited_once_with(thinking=True)
        interaction.followup.send.assert_awaited_once_with(
            "respuesta", allowed_mentions="no mentions",
        )


if __name__ == "__main__":
    unittest.main()
