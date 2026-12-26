import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import patch, Mock
from pathlib import Path
from jarvis import connect, handle


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)

    def test_persistence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tasks.db"
            first = connect(path)
            handle(first, "+ Öl prüfen")
            first.close()
            second = connect(path)
            try:
                self.assertIn("Öl prüfen", handle(second, "liste"))
            finally:
                second.close()

    def test_reopen(self):
        handle(self.db, "+ Termin")
        handle(self.db, "fertig 1")
        self.assertNotIn("Termin", handle(self.db, "liste"))
        self.assertIn("[x]", handle(self.db, "alle"))
        handle(self.db, "offen 1")
        self.assertIn("Termin", handle(self.db, "liste"))

    def test_search(self):
        handle(self.db, "+ Straße 'A'")
        handle(self.db, "+ Büro")
        self.assertEqual(handle(self.db, "suche STRASSE"), "[ ] 1  Straße 'A'")

    def test_invalid(self):
        for command in ["+", "fertig -1", "fertig 3", "offen abc", "?", "plan", "plan now"]:
            ask = Mock()
            self.assertTrue(handle(self.db, command, ask))
            ask.assert_not_called()

    def test_plan(self):
        handle(self.db, "+ privat")
        handle(self.db, "fertig 1")
        handle(self.db, "+ anrufen")
        ask = Mock(return_value="fertig 2")
        handle(self.db, "plan", ask)
        prompt = ask.call_args.args[0]
        self.assertIn("anrufen", prompt)
        self.assertNotIn("privat", prompt)
        self.assertIn("anrufen", handle(self.db, "liste"))

    def test_unavailable(self):
        self.assertIn("Modellserver", handle(self.db, "? Test", Mock(side_effect=TimeoutError)))

    def test_loopback(self):
        received = []
        class Server(BaseHTTPRequestHandler):
            def do_POST(self):
                received.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"choices":[{"message":{"content":"OK"}}]}')
        with HTTPServer(("127.0.0.1", 0), Server) as server:
            server.timeout = 3
            thread = threading.Thread(target=server.handle_request)
            thread.start()
            with patch.dict(os.environ, JARVIS_PORT=str(server.server_port)):
                handle(self.db, "+ privat")
                self.assertEqual(handle(self.db, "? Hallo"), "OK")
            thread.join()
        self.assertEqual(received[0][0], "/v1/chat/completions")
        self.assertEqual(received[0][1]["messages"], [{"role": "user", "content": "Hallo"}])


if __name__ == "__main__":
    unittest.main()
