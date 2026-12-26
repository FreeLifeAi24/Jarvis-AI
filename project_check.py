"""Read-only project context, line evidence, local backups and optional container tests."""
import ast
import datetime
import io
import re
import shutil
import subprocess
import tarfile
import uuid
import zipfile
from pathlib import Path
import tempfile

import workshop

FILES=workshop.SOURCES+workshop.STATIC
TESTS=tuple(n for n in FILES if n.startswith("test_") and n.endswith(".py"))
IMAGE="python:3.12-slim"


def snapshot(draft=None):
    if draft and workshop.read(draft[0])!=draft[1]:
        raise ValueError("Ausgangspunkt wurde verändert.")
    entries={}
    for name in FILES:
        path=workshop.ROOT/name
        if path.resolve().parent!=workshop.ROOT:
            raise ValueError("Ungültiger Projektpfad.")
        entries[name]=draft[2].encode() if draft and name==draft[0] else path.read_bytes()
    return entries


def overview():
    out=[]
    for name in workshop.SOURCES:
        content=workshop.read(name)
        items=[]
        if name.endswith(".py"):
            tree=ast.parse(content)
            items=[f"{n.name}@{n.lineno}" for n in ast.walk(tree)
                   if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and not n.name.startswith("_")]
        elif name.endswith(".js"):
            items=[f"{m[1]}@{i}" for i,line in enumerate(content.splitlines(),1)
                   if (m:=re.search(r"function (\w+)\(",line))]
        elif name.endswith(".html"):
            items=re.findall(r'id="([\w-]+)"',content)
        out.append(f"{name} ({len(content.splitlines())} Zeilen) "+", ".join(items)[:460])
    return "\n".join(out)+"\nTests: "+", ".join(TESTS)


def context(name,query,edit=False):
    terms=set(re.findall(r"[\w]{4,}",query.casefold()))-set("eine einen eine bitte diese datei kann welche meine kannst mein deinen mich".split())
    for topic,related in {"stimm":"voice speak pitch audio","sprach":"voice speech dictate windows",
                          "intern":"research fetch sources","gedäch":"history notes chat","erinner":"remind due",
                          "oberfl":"button render dialog","test":"test draft sandbox"}.items():
        if topic in query.casefold():
            terms.update(related.split())
    def extract(file,budget):
        lines=workshop.read(file).splitlines()
        ranked=sorted(range(len(lines)),key=lambda i:-sum(t in lines[i].casefold() for t in terms))
        chosen=set()
        for center in ranked:
            for i in range(max(0,center-3),min(center+5,len(lines))):
                if i not in chosen and len(lines[i])+10<=budget:
                    chosen.add(i)
                    budget-=len(lines[i])+10
            if budget<25:
                break
        return "\n".join(f"{i+1}|{lines[i]}" for i in sorted(chosen))
    scores=[]
    for file in workshop.SOURCES:
        if file==name:
            continue
        data=workshop.read(file).casefold()
        scores.append((sum(min(data.count(t),4) for t in terms),file))
    others=[file for _,file in sorted(scores,reverse=True)[:3]]
    pieces=[("Projektübersicht",overview()),(name,extract(name,12500 if edit else 9500))]
    pieces.extend((file,extract(file,1500)) for file in others)
    return "\n\n".join(f"### {file}\n{body}" for file,body in pieces)


def evidence(answer,provided):
    refs=[]
    for file,n in re.findall(r"([\w.-]+\.(?:py|js|html|css|ps1)):(\d{1,6})",answer):
        if file not in workshop.SOURCES or (file,n) in refs:
            continue
        refs.append((file,n))
    result=[]
    for file,n in refs[:6]:
        section=provided.split("### "+file+"\n",1)
        lines=section[1].split("\n### ",1)[0].splitlines() if len(section)>1 else []
        match=next((x for x in lines if x.startswith(n+"|")),None)
        if match:
            result.append(file+":"+n+"  "+match.split("|",1)[1].strip()[:160])
    return ("\n\nGezeigte Originalzeilen (Aussage inhaltlich prüfen)\n"+"\n".join(result)
            if result else "\n\nKeine überprüfbare Zeilenangabe im gezeigten Ausschnitt.")


def backup(folder):
    folder.mkdir(parents=True,exist_ok=True)
    label=datetime.datetime.now().strftime("%Y%m%d-%H%M%S")+"-"+uuid.uuid4().hex[:6]
    dest=folder/(label+".zip")
    entries=snapshot()
    with zipfile.ZipFile(dest,"x",zipfile.ZIP_DEFLATED) as z:
        for name,data in entries.items():
            z.writestr(name,data)
    return dest


def backups(folder):
    return sorted([p.name for p in folder.glob("*.zip") if re.fullmatch(r"\d{8}-\d{6}-[a-f0-9]{6}\.zip",p.name)],reverse=True)


def restore(folder,label):
    if label not in backups(folder) or (folder/label).resolve().parent!=folder.resolve():
        raise ValueError("Unbekannte Sicherung.")
    with zipfile.ZipFile(folder/label) as z:
        if set(z.namelist())!=set(FILES) or sum(i.file_size for i in z.infolist())>8000000:
            raise ValueError("Unvollständige Sicherung.")
        data={name:z.read(name) for name in FILES}
    dest=Path(tempfile.mkdtemp(prefix="Wiederhergestellt-",dir=folder.parent))
    for name,raw in data.items():
        (dest/name).write_bytes(raw)
    return dest


def static_check(entries):
    count=0
    for name,raw in entries.items():
        if name.endswith(".py"):
            compile(raw,name,"exec")
            count+=1
    markup=entries["index.html"].decode()
    ids=set(re.findall(r'id="([\w-]+)"',markup))
    missing=set(re.findall(r"\$\('([\w-]+)'\)",entries["ui.js"].decode()))-ids
    if missing:
        raise ValueError("Fehlende Bedienelemente: "+", ".join(sorted(missing)))
    return f"Python-Syntax ({count} Dateien) und Verweise auf HTML-Felder geprüft."


def check(draft):
    try:
        entries=snapshot(draft)
        status=static_check(entries)
    except SyntaxError as exc:
        return False,f"Syntaxfehler {exc.filename}:{exc.lineno} {exc.msg}"
    except (ValueError,OSError) as exc:
        return False,str(exc)
    docker=shutil.which("docker")
    if not docker:
        return None,status+" Docker fehlt. Kein Entwurfscode ausgeführt."
    # No host mounts, no credentials or network. A fixed local Linux image is required.
    buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode="w") as tar:
        for name,raw in entries.items():
            item=tarfile.TarInfo(name)
            item.size=len(raw)
            tar.addfile(item,io.BytesIO(raw))
    cid="jarvis-test-"+uuid.uuid4().hex
    cmd=[docker,"run","--rm","--pull=never","--name",cid,"-i","--network=none",
         "--read-only","--cap-drop=ALL","--security-opt=no-new-privileges","--user=65534:65534",
         "--pids-limit=64","--memory=512m","--cpus=1","--tmpfs","/tmp:rw,noexec,nosuid,size=96m,mode=1777",
         "-w","/tmp",IMAGE,"sh","-c","tar -xf - && timeout 40 python -B -m unittest -v"]
    try:
        with tempfile.TemporaryFile() as logs:
            run=subprocess.run(cmd,input=buf.getvalue(),stdout=logs,stderr=subprocess.STDOUT,timeout=60)
            logs.seek(max(0,logs.tell()-2200))
            tail=logs.read().decode("utf-8","replace")
        if run.returncode==125:
            return None,status+" Docker oder lokales Testimage fehlt. Keine Laufzeittests."
        ok=run.returncode==0 and bool(re.search(r"Ran [1-9]\d* tests?",tail)) and tail.rstrip().endswith("OK")
        return ok,status+("\nContainer-Tests bestanden." if ok else "\nContainer-Test fehlgeschlagen.")+"\n"+tail[-1100:]
    except (OSError,subprocess.TimeoutExpired):
        try:
            subprocess.run([docker,"rm","-f",cid],capture_output=True,timeout=6)
        except (OSError,subprocess.TimeoutExpired):
            pass
        return False,status+" Docker-Test abgebrochen."
