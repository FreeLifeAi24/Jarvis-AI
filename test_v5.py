import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock
import wave
import zipfile

import desktop
import local_ai
import project_check as project
import public_web
import voice_local
import workshop


def reply(text):
    return {"choices":[{"message":{"content":text}}]}


class V5(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        cfg=patch("desktop.DATA",self.root)
        cfg.start()
        self.addCleanup(cfg.stop)
        self.path=self.root/"data.sqlite3"
        self.bot=desktop.Assistant(self.path)
        self.addCleanup(self.bot.db.close)
        self.bot.model="test"

    def run_action(self,action,**kw):
        return self.bot.run(dict(action=action,**kw))

    def test_project(self):
        report=project.overview()
        for file in workshop.SOURCES+project.TESTS:
            self.assertIn(file,report)
        self.assertIn("model_call@",report)

    def test_analyze(self):
        source=workshop.read("ui.js")
        line=next(i for i,s in enumerate(source.splitlines(),1) if "function talk(" in s)
        with patch("desktop.request",return_value=reply(f"ui.js:{line}")) as fake:
            text=self.run_action("code",text="Prüfe Stimme und function talk",source="ui.js")["answer"]
            sent=fake.call_args.args[1]["messages"][0]["content"]
            self.assertIn("voice_local.py",sent)
            self.assertIn("function talk(",text)
            self.assertNotIn("Keine überprüfbare",text)
            self.assertGreaterEqual(sent.count("### "),5)

    def test_bad_evidence(self):
        self.assertIn("Keine überprüfbare",project.evidence("desktop.py:123456",""))
        self.assertIn("Keine überprüfbare",project.evidence("ui.js:300","### ui.js\n3|abc"))

    def test_repair(self):
        original=workshop.read("index.html")[:95]
        change=json.dumps(dict(old=original,new="<!-- v5 -->"+original))
        with patch("desktop.request",side_effect=[reply("invalid"),reply(change)]) as call,patch("project_check.shutil.which",return_value=None):
            ans=self.run_action("edit",text="Kommentar",source="index.html")
            self.assertEqual(call.call_count,2)
            self.assertTrue(ans["draftReady"])
            self.assertIn("Docker fehlt",ans["answer"])

    def test_malformed_edit(self):
        with patch("desktop.request",return_value=reply("{}")) as call:
            ans=self.run_action("edit",text="Änderung",source="index.html")
            self.assertEqual(call.call_count,2)
            self.assertFalse(ans.get("draftReady"))

    def test_backup(self):
        self.run_action("backup")
        label=self.bot.state()["backups"][0]
        self.run_action("restore",text=label)
        folder=next(self.root.glob("Wiederhergestellt-*"))
        self.assertEqual(set(x.name for x in folder.iterdir()),set(project.FILES))
        for name,raw in project.snapshot().items():
            self.assertEqual((folder/name).read_bytes(),raw)
        with self.assertRaises(ValueError):
            project.restore(self.root,"../bad.zip")

    def test_memory(self):
        with patch("desktop.request",return_value=reply("Testantwort")):
            self.run_action("say",text="Einmalige Anfrage")
            self.run_action("preferences",prefs=dict(self.bot.prefs,keep=True))
            self.run_action("say",text="Meine Testfrage")
            self.run_action("say",text="Notizfrage",memory=True)
        other=desktop.Assistant(self.path)
        try:
            restored=other.run({"action":"state"})["restored"]
            self.assertEqual([x["content"] for x in restored],["Meine Testfrage","Testantwort"])
            other.run({"action":"clear"})
            self.assertEqual(other.recall(),[])
        finally:
            other.db.close()

    def test_archive_limit(self):
        self.run_action("preferences",prefs=dict(self.bot.prefs,keep=True))
        with patch("desktop.request",return_value=reply("kurz")) as req:
            for n in range(102):
                self.run_action("say",text=f"Bauteil{n} merken")
            self.assertEqual(self.bot.db.execute("SELECT COUNT(*) FROM conversations").fetchone()[0],100)
            self.run_action("say",text="Wie war Bauteil32?")
            self.assertIn("Bauteil32 merken",str(req.call_args))
        self.run_action("preferences",prefs=dict(self.bot.prefs,keep=False))
        self.assertEqual(self.bot.db.execute("SELECT COUNT(*) FROM conversations").fetchone()[0],0)

    def test_checked_sources(self):
        def fake(q):
            if q=="test":
                return [["A","https://example.org/a","Kurz"],["A","https://example.org/b","Kurz"],
                        ["B","https://example.com/a","Text"]]
            if "example.com" in q:
                raise TimeoutError
            return [["Titel",q,"Inhalt "*50]]
        with patch("public_web.research",side_effect=fake):
            r=public_web.reviewed("test")
            self.assertEqual(len(r),2)
            self.assertIn("abgerufen",r[0][2])
            self.assertIn("Suchauszug",r[1][2])

    def test_missing_source(self):
        with patch("public_web.reviewed",return_value=[["A","https://example.com","x"]]),patch("desktop.request",return_value=reply("[3]")):
            self.assertIn("warning",self.run_action("web",text="test"))

    def test_14b(self):
        repo,files=local_ai.files("Coder14")
        self.assertIn("14B",repo)
        self.assertEqual(files,["qwen2.5-coder-14b-instruct-q4_k_m.gguf"])

    def test_piper(self):
        def fake(cmd,**kwargs):
            self.assertNotIn("Master",str(cmd))
            self.assertEqual(kwargs["input"],b"Master")
            with wave.open(cmd[cmd.index("-f")+1],"wb") as w:
                w.setparams((1,2,22050,0,"NONE","NONE"))
                w.writeframes(bytes(440))
        with patch("voice_local.available",return_value=True),patch("voice_local.subprocess.run",side_effect=fake):
            self.assertEqual(voice_local.speak("Master",.94,.88)[:4],b"RIFF")

    def test_docker_config(self):
        def fake(cmd,**kw):
            self.assertIn("--network=none",cmd)
            self.assertIn("--read-only",cmd)
            self.assertIn("--pull=never",cmd)
            self.assertNotIn("-v",cmd)
            kw["stdout"].write(b"Ran 42 tests in 0.1s\nOK\n")
            return Mock(returncode=0)
        with patch("project_check.shutil.which",return_value="docker"),patch("project_check.subprocess.run",side_effect=fake):
            self.assertTrue(project.check(None)[0])

    def test_static_reject(self):
        source=workshop.read("desktop.py")
        ok,detail=project.check(("desktop.py",source,"def bad("))
        self.assertFalse(ok)
        self.assertIn("desktop.py:1",detail)

    def test_reject_stale(self):
        with self.assertRaises(ValueError):
            project.snapshot(("index.html","incorrect","another"))
