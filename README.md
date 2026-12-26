# Jarvis-AI 0.1.0

Deutschsprachiger Aufgabenassistent für die Windows-Konsole. Die Aufgabenliste funktioniert offline. Optional beantwortet ein lokaler Modellserver Fragen und erstellt aus offenen Aufgaben einen Tagesplan. Dieses Paket enthält kein Sprachmodell.

## Schnellstart

1. Installiere bei Bedarf [Python 3.10 oder neuer](https://www.python.org/downloads/windows/) mit dem Python-Launcher oder Python im PATH.
2. Entpacke das ZIP vollständig. Öffne Start.cmd per Doppelklick. Alternativ starte im Projektordner `python jarvis.py`.
3. Gib die folgenden Zeilen einzeln ein. Die Nummer 1 gilt für eine neue Datenbank.

```text
+ Ersatzteile bestellen
+ Zeichnung prüfen
liste
fertig 1
suche Zeichnung
alle
offen 1
hilfe
ende
```

Jarvis speichert jede Änderung sofort in %LOCALAPPDATA%/Jarvis-AI/tasks.sqlite3, ersatzweise im Ordner Jarvis-AI im Benutzerverzeichnis. Die Datei enthält Klartext. Für eine Sicherung beende Jarvis und kopiere die Datei an einen sicheren Ort.

## Optionales lokales Modell

Starte einen vertrauenswürdigen lokalen Server mit geladenem Chatmodell und kompatibler Schnittstelle für POST /v1/chat/completions. Voreinstellung ist 127.0.0.1 auf Port 8080 mit Modellname local, ohne API-Schlüssel. Wenn dein Server eine andere Portnummer oder Modellkennung nutzt, setze die Werte vor dem Start in PowerShell im Projektordner. Beispiel für ein bereits lokal installiertes qwen3:8b mit kompatiblem Server auf Port 11434.

```powershell
$env:JARVIS_PORT = "11434"
$env:JARVIS_MODEL = "qwen3:8b"
python jarvis.py
```

Mit `? Wie plane ich eine kurze Arbeitspause?` sendest du nur diese Frage. Mit `plan` sendest du alle offenen Aufgaben samt Nummern. Prüfe, ob dein Server Eingaben protokolliert oder weiterleitet. Jarvis folgt keinen HTTP-Weiterleitungen und führt Modellantworten nie als Befehle aus. Bei fehlender Verbindung kannst du deine Aufgaben weiter verwalten. Jede Anfrage steht für sich.

## Entwicklung

Keine externen Python-Pakete nötig. Starte `python -m unittest -v` im Projektordner. Die Tests verwenden temporäre Daten und einen lokalen Testserver. Sie benötigen kein KI-Modell. Für Fehlerberichte bitte Python-Version, Betriebssystem, Schritte und erwartetes Verhalten angeben. Verwende erfundene Aufgaben und lade keine Datenbank hoch.

## Lizenz

[MIT-Lizenz](LICENSE) © 2026 FreeLifeAi24. Für separat installierte Modelle gelten deren eigene Lizenzen.
