"""Optional speech engine. Install only on explicit local invocation."""
import os
from pathlib import Path
import tempfile
import subprocess
import sys
import venv
import wave

BASE=Path(os.getenv("LOCALAPPDATA") or Path.home())/"Jarvis-AI-Test-030"/"Stimme"
EXE=BASE/("Scripts/python.exe" if os.name=="nt" else "bin/python")
VOICE="de_DE-thorsten-high"
MODEL=BASE/(VOICE+".onnx")
FLAGS=getattr(subprocess,"CREATE_NO_WINDOW",0)


def available():
    return EXE.is_file() and MODEL.is_file() and MODEL.with_suffix(".onnx.json").is_file()


def speak(text,rate=1,pitch=1):
    if not available() or not isinstance(text,str) or not 1<=len(text)<=1200:
        raise ValueError("Keine Stimme oder ungültiger Text.")
    # Slow synthesis before pitch-shifting in the player to preserve the requested tempo.
    length=max(.65,min(1.25,float(pitch)))/max(.75,min(1.25,float(rate)))
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/"stimme.wav"
        subprocess.run([str(EXE),"-I","-X","utf8","-m","piper_tts","-m",str(MODEL),
                        "-f",str(path),"--sentence-silence","0.18","--length-scale",str(length)],input=text.encode("utf-8"),
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,
                       timeout=90,creationflags=FLAGS,cwd=folder)
        with wave.open(str(path),"rb") as wav:
            if not wav.getnframes() or path.stat().st_size>16000000:
                raise ValueError("Ungültige Audiodatei.")
        return path.read_bytes()


def install():
    print("Richte die optionale deutsche Stimme in einer eigenen Python-Umgebung ein.")
    print("Download von PyPI und Hugging Face. Sprachsynthese danach auf diesem PC.")
    BASE.mkdir(parents=True,exist_ok=True)
    if not EXE.exists():
        venv.EnvBuilder(with_pip=True).create(BASE)
    cmd=[str(EXE),"-I","-X","utf8","-m"]
    subprocess.run(cmd+["pip","install","--only-binary=:all:","piper-tts==1.9.2"],check=True,cwd=BASE)
    subprocess.run(cmd+["piper_tts.download_voices",VOICE],check=True,cwd=BASE)
    data=speak("Guten Tag, Master. Ich bin bereit. Womit beginnen wir?")
    if os.name=="nt":
        import winsound
        winsound.PlaySound(data,winsound.SND_MEMORY)
    print("Stimmtest bestanden. In Jarvis unter Stimme die Option Piper wählen.")


if __name__=="__main__":
    install()
