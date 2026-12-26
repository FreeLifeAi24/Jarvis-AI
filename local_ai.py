"""Install a verified Windows llama.cpp build and selected GGUF weights, or use an existing server."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import socket
import subprocess
import sys
import time
from urllib.request import Request, urlopen
from urllib.parse import quote
import zipfile

import desktop

RUNTIMES = [["https://github.com/ggml-org/llama.cpp/releases/download/b13718/llama-b13718-bin-win-cpu-x64.zip",27791604,"ca89c205048e38ec40f2408b8b9d1b5092db20c12e1ad4c71596c2c6f96a5c78"],["https://github.com/ggml-org/llama.cpp/releases/download/b13718/llama-b13718-bin-win-vulkan-x64.zip",31191918,"5d23e70dfc05201518b05ec7d5b3f475c8a068febf9faf86e79d6d717597f5af"]]
SC = "SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF"
CODER = "Qwen/Qwen2.5-Coder-7B-Instruct-GGUF"
BASE = Path(os.environ.get("JARVIS_MODELS",str(desktop.DATA / "Modelle"))).expanduser().resolve()
GB = 10**9


def files(tier):
    if tier=="Coder14":
        return "Qwen/Qwen2.5-Coder-14B-Instruct-GGUF", ["qwen2.5-coder-14b-instruct-q4_k_m.gguf"]
    if tier=="Coder":
        return CODER, ["qwen2.5-coder-7b-instruct-q4_k_m.gguf"]
    if tier not in ("Q2_0","IQ2_XS","IQ3_XXS","IQ3_S"):
        raise ValueError("Unbekannte Variante")
    return SC, [f"{tier}/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-{tier}-{i:05d}-of-00002.gguf" for i in (1,2)]


def ram():
    fields = (ctypes.c_ulonglong*8)()
    fields[0] = ctypes.sizeof(fields)
    if os.name=="nt" and ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(fields)):
        return fields[1], fields[2]
    return 0,0


def fetch(url, offset=0):
    headers={"User-Agent":"Jarvis-Private/0.5.0", "Accept-Encoding":"identity"}
    if offset:
        headers["Range"]=f"bytes={offset}-"
    return urlopen(Request(url,headers=headers),timeout=90)


def metadata(tier):
    repo,names=files(tier)
    with fetch("https://huggingface.co/api/models/"+repo+"?blobs=true") as f:
        info=json.load(f)
    by_name={r["rfilename"]:r for r in info["siblings"]}
    result=[]
    for name in names:
        item=by_name[name]["lfs"]
        url=f"https://huggingface.co/{repo}/resolve/{info['sha']}/{quote(name)}?download=true"
        result.append((url,item["size"],item["sha256"]))
    return result


def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for buf in iter(lambda:f.read(4*1024*1024),b""):
            h.update(buf)
    return h.hexdigest()


def download(spec,path):
    url,size,sha=spec
    path.parent.mkdir(parents=True,exist_ok=True)
    part=path.with_suffix(path.suffix+".part")
    if path.exists():
        if path.stat().st_size==size and digest(path)==sha:
            return
        raise ValueError("Vorhandene Datei weicht ab. Bitte umbenennen: "+str(path))
    pos=part.stat().st_size if part.exists() else 0
    if pos>size:
        raise ValueError("Unpassende Teildatei: "+str(part))
    if pos<size:
        with fetch(url,pos) as response:
            if response.status==200:
                pos=0
            elif response.status!=206 or not response.headers.get("Content-Range","").startswith(f"bytes {pos}-"):
                raise ValueError("Downloadposition unklar. Bitte erneut starten.")
            with part.open("ab" if pos else "wb") as out:
                while buf:=response.read(4*1024*1024):
                    pos+=len(buf)
                    if pos>size:
                        raise ValueError("Unerwartete Dateigröße.")
                    out.write(buf)
                    print(f"\r{path.name}  {100*pos/size:5.1f} %",end="",flush=True)
    print("\nPrüfe SHA-256 ...")
    if pos!=size:
        raise ValueError("Download unterbrochen. Zum Fortsetzen erneut starten.")
    if digest(part)!=sha:
        part.rename(part.with_name(part.name+f".defekt-{time.time_ns()}"))
        raise ValueError("Prüfsumme falsch. Datei nicht benutzt. Bitte erneut starten.")
    part.replace(path)


def unpack(archive,target):
    # Extract each launch to a fresh directory, never execute a stale DLL.
    import tempfile
    folder=Path(tempfile.mkdtemp(dir=target,prefix="runtime-"))
    try:
        with zipfile.ZipFile(archive) as z:
            for name in z.namelist():
                if not (folder/name).resolve().is_relative_to(folder):
                    raise ValueError("Ungültiger Archivpfad.")
            z.extractall(folder)
        exe=next(folder.rglob("llama-server.exe"),None)
        if not exe:
            raise ValueError("llama-server.exe fehlt.")
        return folder,exe
    except Exception:
        shutil.rmtree(folder,ignore_errors=True)
        raise


def select(port,name):
    desktop.DATA.mkdir(parents=True,exist_ok=True)
    bot=desktop.Assistant(desktop.DATA/"tasks.sqlite3")
    try:
        state=bot.run({"action":"save","text":name,"port":port})
        if (state["port"],state["model"])!=(port,name) or not name:
            raise ValueError("Modell konnte nicht ausgewählt werden.")
    finally:
        bot.db.close()
    print("Verbunden mit",name)
    desktop.start()


def launch(tier,gpu):
    folder=BASE/tier
    repo,names=files(tier)
    weights=[folder/Path(n).name for n in names]
    runtime=RUNTIMES[int(gpu)]
    archive=BASE/runtime[0].split("/")[-1]
    manifest=folder/"downloads.json"
    if manifest.exists():
        specs=json.loads(manifest.read_text())
        if len(specs)!=len(weights) or not all(a[0].startswith("https://huggingface.co/"+repo+"/resolve/") for a in specs):
            raise ValueError("Ungültige Downloadliste.")
    else:
        specs=metadata(tier)
    pairs=[(runtime,archive),*zip(specs,weights)]
    needed=sum(max(0,spec[1]-sum(f.stat().st_size for f in (p,p.with_suffix(p.suffix+".part")) if f.exists())) for spec,p in pairs)
    free=shutil.disk_usage(BASE).free
    total,available=ram()
    size=sum(s[1] for s in specs)
    print(f"Gewichte: {size/GB:.2f} GB. Noch zu laden: {needed/GB:.2f} GB. Frei: {free/GB:.1f} GB.")
    if free < needed+2*GB:
        raise ValueError("Zu wenig Speicherplatz. Wähle ein anderes Laufwerk mit JARVIS_MODELS.")
    if not gpu and total and total<size+2*GB:
        raise ValueError("Zu wenig RAM für den CPU-Start. Wähle ein kleineres Modell oder nutze GPU und RAM.")
    if available and available<size+4*GB:
        print("Achtung: Knappes freies RAM. Die GPU muss ggf. einen Teil übernehmen. Start kann scheitern.")
    if needed and input("Von GitHub und Hugging Face herunterladen? Tippe JA: ").strip().upper()!="JA":
        return
    folder.mkdir(exist_ok=True)
    if not manifest.exists():
        manifest.write_text(json.dumps(specs))
    for spec,path in pairs:
        download(spec,path)
    tmp,exe=unpack(archive,BASE)
    proc=None
    try:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        alias="Jarvis-"+tier
        args=[str(exe),"-m",str(weights[0]),"--alias",alias,"--host","127.0.0.1","--port",str(port),
              "-c","16384","-np","1","-ngl","auto" if gpu else "0"]
        proc=subprocess.Popen(args,cwd=exe.parent)
        print("Lade Modell. Bitte dieses Fenster geöffnet lassen.")
        for _ in range(600):
            if proc.poll() is not None:
                raise RuntimeError("Modellstart fehlgeschlagen. Prüfe RAM und Treiber. Bei Vulkan ggf. CPU wählen.")
            if alias in desktop.discover(port):
                select(port,alias)
                return
            time.sleep(1)
        raise RuntimeError("Der Modellserver ist noch nicht bereit.")
    finally:
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        shutil.rmtree(tmp,ignore_errors=True)


def main():
    BASE.mkdir(parents=True,exist_ok=True)
    total,free=ram()
    print(f"JARVIS 0.5.0   |   {total/2**30:.1f} GiB RAM, {free/2**30:.1f} GiB verfügbar")
    print("Speicherort:",BASE)
    if (BASE/"Coder"/"downloads.json").exists():
        print("7B-Modellordner vorhanden. Mit Nummer 1 fortsetzen oder vorhandene Dateien nutzen.")
    print("Suche bereits installierte lokale Modelle ...")
    existing=[(p,m) for p in (11434,8080,1234) for m in desktop.discover(p)]
    for i,(p,m) in enumerate(existing,10):
        print(i, " ",m,"  Port",p)
    print("""
 1   Qwen2.5-Coder 7B   4,68 GB   Einstieg für Programmierung
 2   SC117 Qwen3.8 Flash Next  Q2_0     ca. 67 GB
 3   SC117 Qwen3.8 Flash Next  IQ2_XS   ca. 68 GB
 4   SC117 Qwen3.8 Flash Next  IQ3_XXS  ca. 76 GB
 5   SC117 Qwen3.8 Flash Next  IQ3_S    ca. 84 GB
 6   Qwen2.5-Coder 14B   8,99 GB   Programmierung, mehr RAM nötig
 0   Nur Oberfläche starten
Die SC117-Varianten sind Community-Modelle (abliterated).
Dateigröße ist nicht gleich Arbeitsspeicherbedarf.
""")
    choice=int(input("Nummer wählen: "))
    if choice==0:
        desktop.start()
    elif 10<=choice<10+len(existing):
        select(*existing[choice-10])
    elif 1<=choice<=6:
        if os.name!="nt" or platform.machine().lower() not in ("amd64","x86_64"):
            raise ValueError("Das Installationspaket unterstützt Windows x64.")
        while True:
            mode=input("V für Vulkan-GPU, Enter für CPU: ").strip().lower()
            if mode in ("v",""):
                break
            print("Bitte nur V oder Enter. JA wird erst für den Download abgefragt.")
        launch(["Coder","Q2_0","IQ2_XS","IQ3_XXS","IQ3_S","Coder14"][choice-1],mode=="v")
    else:
        raise ValueError("Ungültige Auswahl.")


if __name__=="__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Beendet.")
    except Exception as exc:
        print("Start nicht möglich:",str(exc).split("?")[0][:400])
        sys.exit(1)
