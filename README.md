# Jarvis-AI 0.2.0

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

## Mehrere Schritte mit einem Auftrag

Dieses Beispiel funktioniert ohne Sprachmodell. Gib die Zeilen nacheinander ein.

```text
auftrag Notiere Ersatzteile bestellen und dann suche nach Ersatzteile
ausführen
```

Jarvis zeigt zuerst die geplanten Schritte an. Erst nach deiner Bestätigung legt er die Aufgabe an und sucht danach. Mit `abbrechen` verwirfst du die Vorschau. Ein neuer Auftrag ersetzt die vorherige Vorschau. Beim Schließen verschwindet sie ebenfalls. Ein Fehler während der Ausführung macht alle Änderungen des Auftrags rückgängig. Prüfe bei einem Datenbankfehler vor einem erneuten Versuch die Aufgabenliste.

Der Offline-Planer erkennt feste Formulierungen wie `notiere Text`, `zeige offene Aufgaben`, `zeige alle Aufgaben`, `suche nach Text`, `erledige Aufgabe 1` und `öffne Aufgabe 1 wieder`. Trenne maximal zehn Schritte mit Semikolon, „danach“ oder „und dann“. Diese Wörter trennen auch innerhalb eines Titels. Für solche Titel nutze direkt `+ Text`. Einzelbefehle wirken wie bisher sofort.

## Optionales lokales Modell

Starte einen vertrauenswürdigen lokalen Server mit geladenem Chatmodell und kompatibler Schnittstelle für POST /v1/chat/completions. Voreinstellung ist 127.0.0.1 auf Port 8080 mit Modellname local, ohne API-Schlüssel. Wenn dein Server eine andere Portnummer oder Modellkennung nutzt, setze die Werte vor dem Start in PowerShell im Projektordner. Beispiel für ein bereits lokal installiertes qwen3:8b mit kompatiblem Server auf Port 11434.

```powershell
$env:JARVIS_PORT = "11434"
$env:JARVIS_MODEL = "qwen3:8b"
python jarvis.py
```

Mit `? Wie plane ich eine kurze Arbeitspause?` sendest du nur diese Frage. Mit `plan` sendest du alle offenen Aufgaben samt Nummern. Prüfe, ob dein Server Eingaben protokolliert oder weiterleitet. Jarvis folgt keinen HTTP-Weiterleitungen. Bei fehlender Verbindung kannst du deine Aufgaben weiter verwalten. Jede Anfrage steht für sich.

Für freiere Formulierungen nutze etwa `ki-auftrag Setze Druckerpapier auf meine Liste und zeige danach alle Aufgaben`. Nur dieser Auftrag und die Werkzeugbeschreibung gehen an den konfigurierten Server. Jarvis prüft den zurückgegebenen JSON-Plan und zeigt ihn vor der Ausführung an. Kontrolliere Titel und Nummern, da das Modell dich missverstehen kann. Für Statusänderungen muss eine vorhandene Nummer im Auftrag stehen. Die sechs Werkzeuge können nur Aufgaben anlegen, auflisten, suchen und ihren Status ändern. Es gibt keinen Zugriff auf die Windows-Shell.

## Entwicklung

Keine externen Python-Pakete nötig. Starte `python -m unittest -v` im Projektordner. Die Tests verwenden temporäre Daten und einen lokalen Testserver. Sie benötigen kein KI-Modell. Für Fehlerberichte bitte Python-Version, Betriebssystem, Schritte und erwartetes Verhalten angeben. Verwende erfundene Aufgaben und lade keine Datenbank hoch.

## Lizenz

[MIT-Lizenz](LICENSE) © 2026 FreeLifeAi24. Für separat installierte Modelle gelten deren eigene Lizenzen.
