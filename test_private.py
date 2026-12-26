import hashlib
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import desktop
import local_ai
import public_web
import workshop


class PrivateTests(unittest.TestCase):
    def setUp(self):
        self.bot=desktop.Assistant(":memory:")
        self.addCleanup(self.bot.db.close)
        self.bot.model="test"
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder=Path(self.temp.name)

    def test_sc(self):
        for tier in ("Q2_0","IQ2_XS","IQ3_XXS","IQ3_S"):
            repo,names=local_ai.files(tier)
            self.assertTrue(repo.startswith("SC117/"))
            self.assertEqual(len(names),2)
            self.assertIn("00002-of-00002",names[1])

    def test_resume(self):
        path=self.folder/"data.gguf"
        path.with_suffix(".gguf.part").write_bytes(b"abc")
        r=BytesIO(b"def")
        r.status=206
        r.headers={"Content-Range":"bytes 3-5/6"}
        with patch("local_ai.fetch",return_value=r) as get:
            local_ai.download(("test",6,hashlib.sha256(b"abcdef").hexdigest()),path)
            get.assert_called_once_with("test",3)
            self.assertEqual(path.read_bytes(),b"abcdef")

    def test_mismatch(self):
        path=self.folder/"a.gguf"
        r=BytesIO(b"bad")
        r.status=200
        with patch("local_ai.fetch",return_value=r), self.assertRaises(ValueError):
            local_ai.download(("test",3,"0"*64),path)
        self.assertFalse(path.exists())

    def test_reject_zip(self):
        path=self.folder/"a.zip"
        with ZipFile(path,"w") as z:
            z.writestr("../example.txt","X")
        with self.assertRaises(ValueError):
            local_ai.unpack(path,self.folder)

    def test_private_address(self):
        for host in ("127.0.0.1","::1","10.0.0.1","169.254.169.254","::ffff:127.0.0.1"):
            with self.assertRaises(ValueError):
                public_web.address(host)

    def test_url(self):
        for url in ("file:///x","http://example.org","https://name:secret@example.org","https://example.org:8080"):
            with self.assertRaises(ValueError):
                public_web.parts(url)

    def test_search(self):
        page='<a class="result__a" href="https://example.org">Titel</a><a class="result__snippet">Inhalt</a>'
        with patch("public_web.fetch",return_value=("https://example.org",page)):
            self.assertEqual(public_web.research("Frage"),[["Titel","https://example.org","Inhalt"]])

    def test_web_privacy(self):
        self.bot.run(dict(text="Merke dir: Geheimtext"))
        self.bot.history=[{"role":"user","content":"Privater Chat"}]
        with patch("public_web.fetch",return_value=("https://example.org","<script>Versteckt</script>Artikel")) as fetch, patch("desktop.request") as model:
            model.return_value={"choices":[{"message":{"content":"fertig 1"}}]}
            answer=self.bot.run(dict(action="web",text="https://example.org"))
            fetch.assert_called_once_with("https://example.org")
            for s in ("Versteckt","Privater Chat","Geheimtext"):
                self.assertNotIn(s,str(model.call_args))
            self.assertEqual(answer["answer"],"fertig 1")
            self.assertEqual(answer["tasks"],[])

    def test_denied_source(self):
        with self.assertRaises(ValueError):
            workshop.read("../tasks.sqlite3")

    def test_bad_edits(self):
        for old,new in (("x","y"),("x=x","def :"),("missing","other")):
            with self.assertRaises((ValueError,SyntaxError)):
                workshop.candidate("file.py","x=x",json.dumps(dict(old=old,new=new)))

    def test_copy(self):
        source=workshop.read("index.html")
        answer=json.dumps(dict(old=source[:90],new="<!-- local test -->"+source[:90]))
        with patch("desktop.DATA",self.folder),patch("desktop.request",return_value={"choices":[{"message":{"content":answer}}]}),patch("project_check.shutil.which",return_value=None):
            r=self.bot.run(dict(action="edit",text="Gruß ändern",source="index.html"))
            self.assertTrue(r["draftReady"])
            self.assertFalse(list(self.folder.glob("**/*.zip")))
            self.assertTrue(self.bot.run({"action":"export"})["exported"])
            path=next((self.folder/"Entwuerfe").glob("Entwurf-*.zip"))
            with ZipFile(path) as z:
                self.assertIn("<!-- local test -->",z.read("Jarvis-Entwurf/index.html").decode())
                self.assertFalse(any("sqlite" in n for n in z.namelist()))
                self.assertTrue(z.testzip() is None)
            self.assertEqual(workshop.read("index.html"),source)
            self.assertIsNone(self.bot.draft)

    def test_clear(self):
        self.bot.draft="old"
        self.bot.discussion=[{"role":"user","content":"old"}]
        self.bot.run(dict(action="clear"))
        self.assertFalse(self.bot.discussion)
        self.assertIsNone(self.bot.draft)
