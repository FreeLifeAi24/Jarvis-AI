from datetime import datetime
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from desktop import Assistant
from schedule_local import parse


class ReminderTests(unittest.TestCase):
    def setUp(self):
        self.bot = Assistant(":memory:")
        self.addCleanup(self.bot.db.close)
        self.now = int(datetime(2026,12,31,20,30).timestamp())
        clock = patch("desktop.time.time",return_value=self.now)
        self.clock=clock.start()
        self.addCleanup(clock.stop)

    def send(self,text,action="say",**options):
        return self.bot.run(dict(text=text,action=action,**options))

    def test_from_chat(self):
        r=self.send("Erinnere mich in 10 Minuten an die Pause.")
        self.assertEqual(r["reminders"],[(1,self.now+600,"die Pause")])
        self.assertEqual(r["tasks"],[])

    def test_calendar(self):
        for text in ("morgen um 8 Uhr","um 08:00","morgen um 8.00 Uhr"):
            due,_=parse("Erinnere mich "+text+" an Frühstück",self.now)
            self.assertEqual(datetime.fromtimestamp(due),datetime(2027,1,1,8))

    def test_invalid_times(self):
        for text in ("heute um 08:00","um 30:65","in 0 Minuten","in 99999 Stunden","später"):
            with patch("desktop.request") as model:
                self.bot.model="demo"
                r=self.send("Erinnere mich "+text+" an Arbeit")
                self.assertFalse(r["reminders"])
                model.assert_not_called()

    def test_dismiss(self):
        self.send("Kaffee","remind",due=self.now+30)
        self.assertFalse(self.send("1","dismiss")["reminders"])

    def test_snooze(self):
        self.send("Pause","remind",due=self.now+60)
        self.clock.return_value=self.now+65
        self.assertEqual(self.send("1","snooze")["reminders"][0][1],self.now+665)
        self.clock.return_value=self.now+90
        self.assertEqual(self.send("1","snooze")["reminders"][0][1],self.now+665)

    def test_future(self):
        self.assertFalse(self.send("X","remind",due=self.now-1)["saved"])
        self.assertFalse(self.send("X","remind",due=True)["saved"])
        self.assertFalse(self.send("X"*201,"remind",due=self.now+60)["saved"])

    def test_summary(self):
        self.send("+ fertig")
        self.send("fertig 1")
        self.send("+ offen")
        self.send("Erinnere mich morgen um 7 an Bahnhof")
        self.send("Erinnere mich in 1 Stunde an Essen")
        self.clock.return_value=self.now+3601
        msg=self.send("Was steht heute an?")["answer"]
        self.assertIn("Essen",msg)
        self.assertIn("Fällig",msg)
        self.assertNotIn("Bahnhof",msg)
        self.assertIn("offen",msg)
        self.assertNotIn("fertig",msg)

    def test_persistent(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"db"
            b=Assistant(path)
            b.run(dict(action="remind",text="Termin",due=self.now+30))
            b.db.close()
            b=Assistant(path)
            try:
                self.assertEqual(b.state()["reminders"][0][2],"Termin")
            finally:
                b.db.close()

    def test_model_check(self):
        self.send("Merke dir: Nur privat")
        self.send("+ Testaufgabe")
        with patch("desktop.request",return_value={"choices":[{"message":{"content":"OK"}}]}) as request:
            self.assertIn("Antwort",self.send("demo","check",port=8080)["check"])
            self.assertNotIn("privat",str(request.call_args))
            self.assertNotIn("Testaufgabe",str(request.call_args))
            self.assertEqual(self.bot.model,"")

    def test_model_failure(self):
        with patch("desktop.request",side_effect=ConnectionRefusedError):
            self.assertIn("Keine Verbindung",self.send("demo","check",port=8080)["check"])
