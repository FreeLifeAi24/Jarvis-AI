"""Only package source files are eligible. No execution of generated code."""
import ast
import difflib
import json
from pathlib import Path
import re
import zipfile

ROOT=Path(__file__).resolve().parent
SOURCES=("desktop.py","ui.js","style.css","index.html","planner.py","jarvis.py","workshop.py",
         "public_web.py","schedule_local.py","local_ai.py","dictate.ps1","project_check.py","voice_local.py")
STATIC=("README.txt","Start.cmd","KI-Start.cmd","Konsole.cmd","LICENSE","test_desktop.py",
        "test_jarvis.py","test_planner.py","test_schedule.py","test_private.py","test_v5.py","Stimme.cmd","Tests.cmd","Testumgebung.cmd")


def read(name):
    if name not in SOURCES or (ROOT/name).resolve().parent!=ROOT:
        raise ValueError("Unbekannte Datei.")
    return (ROOT/name).read_text(encoding="utf-8")


def candidate(name,source,reply):
    raw=re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$","",reply.strip())
    change=json.loads(raw)
    old,new=change["old"],change["new"]
    if not isinstance(old,str) or not old.strip() or not isinstance(new,str) or source.count(old)!=1 or old==new:
        raise ValueError("Keine eindeutige Änderung.")
    result=source.replace(old,new,1)
    if not result.strip() or len(result)>len(source)+12000:
        raise ValueError
    if name.endswith(".py"):
        ast.parse(result,filename=name)
    diff="".join(difflib.unified_diff(source.splitlines(True),result.splitlines(True),name,name+" (Entwurf)"))
    return result,diff


def export(directory,draft):
    name,source,updated=draft
    if read(name)!=source:
        raise ValueError("Die Datei wurde inzwischen geändert.")
    import uuid
    directory.mkdir(exist_ok=True,parents=True)
    path=directory/("Entwurf-"+uuid.uuid4().hex[:12]+".zip")
    with zipfile.ZipFile(path,"x",zipfile.ZIP_DEFLATED) as z:
        for item in SOURCES+STATIC:
            if (ROOT/item).resolve().parent!=ROOT:
                raise ValueError
            z.writestr("Jarvis-Entwurf/"+item,updated.encode() if item==name else (ROOT/item).read_bytes())
    return str(path)
