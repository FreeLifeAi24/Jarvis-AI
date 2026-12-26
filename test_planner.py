import sqlite3
import unittest
from unittest.mock import Mock

from jarvis import connect, handle


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)

    def send(self, command, ask=None):
        return handle(self.db, command, ask)

    def test_offline(self):
        model = Mock()
        result = self.send("auftrag Notiere Brot und dann suche nach Brot", model)
        model.assert_not_called()
        self.assertIn("2. suche Brot", result)
        self.assertNotIn("Brot", self.send("liste"))
        self.assertIn("[ ] 1  Brot", self.send("ausführen"))
        self.assertIn("Keine Vorschau", self.send("ausführen"))

    def test_cancel(self):
        self.send("auftrag notiere Brot")
        self.send("abbrechen")
        self.send("ausführen")
        self.assertNotIn("Brot", self.send("alle"))

    def test_actions(self):
        self.send("+ Plan")
        self.assertIn("(Plan)", self.send("auftrag Markiere Aufgabe 1 als erledigt; alle"))
        self.assertIn("[x]", self.send("ausfuehren"))
        self.send("auftrag Öffne Aufgabe 1 wieder danach zeige offene Aufgaben")
        self.assertIn("[ ] 1", self.send("ausführen"))

    def test_model(self):
        self.send("+ Vertraulich")
        ask = Mock(return_value='["+ Brot", "liste"]')
        self.assertIn("Vorschau", self.send("ki-auftrag Brot eintragen und Liste zeigen", ask))
        self.assertNotIn("Vertraulich", ask.call_args.args[0])
        self.assertIn("Brot", self.send("ausführen"))

    def test_reject(self):
        self.send("+ Original")
        for bad in ('["fertig 1"]', '["+ X", "ende"]', '["plan"]', '["? Test"]',
                    '["liste", false]', '[]', '{}', '["ausführen"]', 'kein JSON',
                    '["suche X\\nende"]', '["+" ]', '["liste",' * 11 + '0]'):
            self.send("auftrag notiere alt")
            self.assertIn("Kein gültiger", self.send("ki-auftrag zeige Aufgaben", lambda _: bad))
            self.assertIn("Keine Vorschau", self.send("ausführen"))
            self.assertEqual(self.send("alle"), "[ ] 1  Original")

    def test_missing(self):
        self.assertIn("fehlt", self.send("auftrag notiere Brot; fertig 4"))
        self.assertIn("Keine Vorschau", self.send("ausführen"))

    def test_limit(self):
        self.assertIn("Kein gültiger", self.send("auftrag " + ";".join(["liste"] * 11)))

    def test_rollback(self):
        self.send("auftrag notiere A; notiere B")
        self.db.execute("""CREATE TRIGGER blocked BEFORE INSERT ON tasks
                         WHEN NEW.title='B' BEGIN SELECT RAISE(ABORT, 'blocked'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.send("ausführen")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0], 0)

    def test_disconnect(self):
        self.assertIn("Offline", self.send("ki-auftrag Test", Mock(side_effect=TimeoutError)))
        self.assertIn("Keine Vorschau", self.send("ausführen"))
