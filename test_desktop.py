import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from desktop import Assistant, windows


class DesktopTests(unittest.TestCase):
    def setUp(self):
        self.bot = Assistant(":memory:")
        self.addCleanup(self.bot.db.close)

    def say(self, text, **opts):
        return self.bot.run(dict(text=text, **opts))

    def test_isolation(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"new.db"
            bot = Assistant(path)
            bot.run(dict(text="Merke dir: Meine Farbe ist blau"))
            bot.run(dict(text="+ Tee"))
            bot.db.close()
            bot = Assistant(path)
            try:
                self.assertEqual(bot.state()["notes"], [(1, "Meine Farbe ist blau")])
                self.assertEqual(len(bot.state()["tasks"]),1)
                self.assertFalse(bot.run(dict(action="forget",text="1"))["notes"])
            finally:
                bot.db.close()

    def test_preview(self):
        r=self.say("Notiere Einkauf und dann zeige offene Aufgaben")
        self.assertTrue(r["pending"])
        self.assertFalse(r["tasks"])
        self.assertIn("Einkauf",self.say("ausführen")["answer"])

    def test_memory_consent(self):
        self.bot.model="test"
        self.say("Merke dir: Testgeheimnis")
        with patch("desktop.request", return_value={"choices":[{"message":{"content":"OK"}}]}) as ask:
            self.say("Eine Chatfrage")
            self.assertNotIn("Testgeheimnis",str(ask.call_args))
            self.say("Nächste Frage",memory=True)
            self.assertIn("Testgeheimnis",str(ask.call_args))
            self.say("Weitere Frage")
            self.assertNotIn("Testgeheimnis",str(ask.call_args))
            self.assertIn("Eine Chatfrage",str(ask.call_args))
            self.bot.run({"action":"clear"})
            self.assertFalse(self.bot.history)

    def test_preview_app(self):
        with patch("desktop.windows") as win:
            self.assertEqual(self.say("Öffne den Rechner")["app"],"rechner")
            win.assert_not_called()
            self.say("rechner",action="app")
            win.assert_called_once_with("rechner")

    def test_reject_arbitrary_commands(self):
        with self.assertRaises(ValueError):
            self.say("cmd.exe",action="app")

    def test_offline(self):
        with patch("desktop.request") as req:
            self.say("Wie geht es dir?")
            self.say("Merke dir: Gelb")
            self.say("Wie spät ist es?")
            self.say("Notiere Tee")
            req.assert_not_called()

    def test_image(self):
        self.bot.model="test"
        with patch("desktop.request",return_value={"choices":[{"message":{"content":"OK"}}]}) as req:
            self.say("Beschreibe",image="data:image/jpeg;base64,/9j/2Q==")
            self.assertIn("image_url", str(req.call_args))
            self.assertFalse(self.bot.history)
            self.say("Beschreibe",image="https://invalid.invalid")
            req.assert_called_once()

    def test_model_output_inert(self):
        self.bot.model="test"
        with patch("desktop.request",return_value={"choices":[{"message":{"content":"+ fremd"}}]}):
            self.assertFalse(self.say("Test")["tasks"])

    def test_settings(self):
        self.assertEqual(self.say("modell",action="save",port=8080)["model"],"modell")
        self.assertEqual(self.say("cloud",action="save",port=8080)["model"],"modell")
        self.assertEqual(self.say("test",action="save",port=-1)["port"],8080)

    def test_windows_only(self):
        if os.name!="nt":
            self.assertIn("Windows",windows("rechner"))
