import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import aiohttp
import discord

from bot import MoonAI


class MoonAITests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = str(Path(directory.name) / "test.sqlite3")
        self.bot = MoonAI("dummy-key", "Org/MoonOS", (123,), (456,), self.db, owner_id=789)

    async def test_command_and_mention(self):
        self.assertEqual({c.name for c in self.bot.tree.get_commands()}, {"moon", "moon_proyecto"})
        self.assertEqual([p.name for p in self.bot.tree.get_command("moon").parameters], ["pregunta"])
        self.assertFalse(self.bot.intents.message_content)
        self.bot._connection.user = SimpleNamespace(id=99)
        self.bot.answer = AsyncMock(return_value="Respuesta")
        channel = AsyncMock()
        channel.id = 456
        message = SimpleNamespace(
            guild=SimpleNamespace(id=123), author=SimpleNamespace(id=789, bot=False),
            raw_mentions=[99], content="<@99> ¿Cómo veo el espacio en disco?", channel=channel,
        )
        await self.bot.on_message(message)
        self.bot.answer.assert_awaited_once_with(789, "¿Cómo veo el espacio en disco?", "guild:123:456:789")
        channel.send.assert_awaited_once_with("Respuesta")
        message.guild.id = 321
        await self.bot.on_message(message)
        self.assertEqual(channel.send.await_count, 1)

    async def test_private_owner_and_community_guild(self):
        self.bot.answer = AsyncMock(return_value="Respuesta")
        self.bot._connection.user = SimpleNamespace(id=99)
        channel = AsyncMock()
        channel.id = 456
        message = SimpleNamespace(guild=None, author=SimpleNamespace(id=111, bot=False),
                                  content="Hola", channel=channel)
        await self.bot.on_message(message)
        self.bot.answer.assert_not_awaited()
        channel.send.assert_not_awaited()
        message.guild = SimpleNamespace(id=123)
        await self.bot.on_message(message)
        self.bot.answer.assert_not_awaited()
        message.content = "<@99> Hola"
        await self.bot.on_message(message)
        self.bot.answer.assert_awaited_once_with(111, "Hola", "guild:123:456:111")
        message.author.id = 789
        message.guild = None
        message.content = "Hola"
        await self.bot.on_message(message)
        self.bot.answer.assert_awaited_with(789, "Hola", "dm:789")
        self.assertEqual(channel.send.await_count, 2)
        message.guild = SimpleNamespace(id=321)
        message.content = "<@99> Hola"
        await self.bot.on_message(message)
        self.assertEqual(self.bot.answer.await_count, 2)
        interaction = SimpleNamespace(user=SimpleNamespace(id=111), guild_id=None, channel_id=456,
                                      response=AsyncMock(), followup=AsyncMock())
        await self.bot.slash_ask(interaction, "Hola")
        interaction.response.send_message.assert_awaited_once_with("Acceso restringido.", ephemeral=True)
        self.assertEqual(self.bot.answer.await_count, 2)
        interaction.guild_id = 123
        await self.bot.slash_ask(interaction, "Hola")
        interaction.response.defer.assert_awaited_once_with(thinking=True, ephemeral=False)
        self.bot.answer.assert_awaited_with(111, "Hola", "guild:123:456:111")
        self.assertEqual(self.bot.answer.await_count, 3)

    async def test_memory_followup_and_isolation(self):
        scope = self.bot.memory_scope(789, None, 456)
        self.bot.budget.accept = Mock(return_value=None)
        self.bot.json_request = AsyncMock(side_effect=[
            {"choices": [{"message": {"content": "RESPUESTA: ¿Cuánta RAM tienes?"}}]},
            {"choices": [{"message": {"content": "RESPUESTA: Con 4 GB, prueba el modo Live."}}]},
        ])
        await self.bot.answer(789, "Tengo un portátil antiguo", scope)
        await self.bot.answer(789, "4 GB", scope)
        sent = self.bot.json_request.await_args.kwargs["json"]["messages"]
        self.assertEqual(sent[1:], [
            {"role": "user", "content": "Tengo un portátil antiguo"},
            {"role": "assistant", "content": "¿Cuánta RAM tienes?"},
            {"role": "user", "content": "4 GB"},
        ])
        restarted = MoonAI("dummy-key", "", (123,), (), self.db, owner_id=789)
        self.assertEqual(len(restarted.memory_history(scope)), 4)
        self.assertEqual(restarted.memory_history(restarted.memory_scope(789, 123, 456)), [])
        self.assertEqual(restarted.memory_history(restarted.memory_scope(111, 123, 456)), [])
        self.assertIsNone(restarted.memory_scope(111, None, 456))
        self.assertIn("Borré", await restarted.answer(789, "!olvidar", scope))
        self.assertEqual(restarted.memory_history(scope), [])

    async def test_memory_limits_and_expiry(self):
        scope = "dm:789"
        for i in range(10):
            self.bot.remember(scope, str(i), "respuesta")
        self.assertEqual(len(self.bot.memory_history(scope)), 12)
        self.assertEqual(self.bot.memory_history(scope)[0]["content"], "4")
        self.bot.remember(scope, "gsk_" + "x" * 40, "respuesta")
        self.assertEqual(self.bot.memory_history(scope)[0]["content"], "4")
        with sqlite3.connect(self.db) as conn:
            conn.execute("UPDATE conversation_turns SET created = 0")
        self.assertEqual(self.bot.memory_history(scope), [])

    async def test_owner_announcement(self):
        channel = Mock(spec=discord.TextChannel, guild=SimpleNamespace(id=123))
        channel.send = AsyncMock()
        self.bot.get_channel = Mock(return_value=channel)
        private = AsyncMock()
        message = SimpleNamespace(guild=None, author=SimpleNamespace(id=111, bot=False),
                                  content="!anuncio Prueba", channel=private)
        await self.bot.on_message(message)
        channel.send.assert_not_awaited()
        message.author.id = 789
        await self.bot.on_message(message)
        channel.send.assert_awaited_once()
        self.assertEqual(channel.send.await_args.args, ("Prueba",))
        private.send.assert_awaited_once_with("Anuncio publicado.")

    async def test_response_filters_and_cooldown(self):
        self.bot.json_request = AsyncMock(
            return_value={"choices": [{"message": {"content": "RESPUESTA: Usa df -h. \U0001F680"}}]}
        )
        self.assertIn("Retira", await self.bot.answer(10, "gsk_" + "x" * 40))
        self.bot.json_request.assert_not_awaited()
        self.assertEqual(await self.bot.answer(10, "¿Cómo veo el espacio?"), "Usa df -h.")
        self.assertIn("Espera", await self.bot.answer(11, "Hola"))
        self.bot.json_request.assert_awaited_once()

    async def test_429_applies_backoff(self):
        self.bot.json_request = AsyncMock(
            side_effect=aiohttp.ClientResponseError(None, (), status=429, headers={"Retry-After": "90"})
        )
        self.assertIn("límite temporal", await self.bot.answer(10, "Hola"))
        self.assertIn("límite temporal", await self.bot.answer(11, "Hola"))
        self.bot.json_request.assert_awaited_once()

    async def test_daily_quota_survives_restart(self):
        from contextlib import closing
        from time import time

        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("INSERT INTO quota VALUES (?, 100)", (int(time() // 86400),))
        restarted = MoonAI("dummy-key", "", (), (), self.db)
        restarted.json_request = AsyncMock()
        self.assertIn("límite diario", await restarted.answer(10, "Hola"))
        restarted.json_request.assert_not_awaited()

    async def test_public_source_and_announcement_deduplication(self):
        link = "https://github.com/Org/MoonOS"

        def release(number, prerelease=False):
            return {
                "id": number, "tag_name": f"v{number}", "html_url": f"{link}/releases/tag/v{number}",
                "draft": False, "prerelease": prerelease, "published_at": f"2026-10-0{number}T00:00:00Z",
            }

        metadata = {"full_name": "Org/MoonOS", "private": False}
        channel = Mock(spec=discord.TextChannel, guild=SimpleNamespace(id=123))
        channel.send = AsyncMock()
        self.bot.get_channel = Mock(return_value=channel)
        self.bot.json_request = AsyncMock(side_effect=[metadata, [release(1)]])
        await self.bot.sync_project()
        channel.send.assert_not_awaited()
        self.assertIn("v1", self.bot.project())
        self.bot.json_request.side_effect = [metadata, [release(3, True), release(1), release(2)]]
        await self.bot.sync_project()
        channel.send.assert_awaited_once_with(f"Nueva versión estable de MoonOS: v2\n<{link}/releases/tag/v2>")
        self.assertIn("v2", self.bot.project())
        restarted = MoonAI("dummy-key", "Org/MoonOS", (123,), (456,), self.db)
        restarted.get_channel = self.bot.get_channel
        restarted.json_request = AsyncMock(side_effect=[metadata, [release(2), release(1)]])
        await restarted.sync_project()
        self.assertEqual(channel.send.await_count, 1)
        restarted.json_request.side_effect = [{**metadata, "private": True}]
        await restarted.sync_project()
        self.assertNotIn(link, restarted.project())


if __name__ == "__main__":
    unittest.main()
