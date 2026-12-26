JARVIS 0.5.0    |    Private Windows-Testversion

SCHNELLSTART FÜR BESTEHENDE INSTALLATIONEN
1. Jarvis 0.4.0 beenden. Neuen Ordner vollständig entpacken. Den alten
   Ordner behalten. Die bisherige Datenbank und Gewichte werden verwendet.
   Für eine Datensicherung bei geschlossenem Programm tasks.sqlite3 aus
   %LOCALAPPDATA%\Jarvis-AI-Test-030 separat sichern.
2. Für die zusätzliche lokale Männerstimme einmal Stimme.cmd ausführen.
   Das ist optional. Bei Problemen sind die Browserstimmen weiter nutzbar.
3. KI-Start.cmd starten, 1 für den bisherigen Qwen-Coder wählen.
   V verwendet Vulkan. Enter wählt CPU. Vorhandene Gewichte im bisherigen
   Verzeichnis werden geprüft und wiederverwendet.
4. Oben „Stimme“ öffnen, Profil „Butler“, „Hörprobe“ und „Antworten
   automatisch vorlesen“ auswählen. Danach speichern.
5. Als ersten Test „Projekt“ und „Übersicht“ öffnen. Wähle im Dialog
   „Code besprechen“, die Datei ui.js und frage z. B. „Wie spielt die
   Funktion talk Sprache ab? Belege die Antwort mit Datei und Zeile.“

DEUTSCHE STIMME
Stimme.cmd installiert piper-tts 1.9.2 und de_DE-thorsten-high lokal
in einer eigenen virtuellen Python-Umgebung unter Jarvis-AI-Test-030.
Installationsquellen sind PyPI und die Piper-Stimmen auf Hugging Face.
Dieser Schritt benötigt Internet. Im Betrieb wird Text lokal synthetisiert.
Die deutsche Sprecherstimme ist eigenständig, kein Klon des Filmschauspielers.
Die Tonhöhe und das Tempo des Profils sind 0,88 und 0,94. Wähle „Neutral“
für Normaltempo. Chrome oder Edge sind empfohlen. Manche Browserstimmen
ignorieren Tonhöhe. Der erste Piper-Satz kann ein paar Sekunden benötigen.
Zum Abbrechen der Wiedergabe „Stimme“ anklicken. Ein Klick auf „Mikrofon“
stoppt das Vorlesen ebenfalls. Die Spracherkennung bleibt separat.

GEDÄCHTNIS UND PRIVATSPHÄRE
Unter „Gedächtnis“ kannst du die lokale Speicherung freier Gespräche
einschalten. Voreinstellung aus. Bis zu 100 Frage-Antwort-Paare werden
im Klartext gespeichert. Die letzten sechs werden beim Start angezeigt.
Bei einer neuen Frage können zusätzlich zwei ältere passende Auszüge an den
lokalen Modellserver gehen. Anfragen mit Bildern, freigegebenen Notizen,
Internetrecherche, Quellcode und Aufgabenbefehle landen nicht im Archiv.
„Dialog leeren“ löscht den gespeicherten Gesprächsverlauf. Deaktivieren
entfernt die Archivdaten ebenfalls. Die offenen Sprechblasen bleiben bis
zum Leeren oder Neuladen sichtbar. Aufgaben und explizite Notizen bleiben.

PROGRAMMSICHERUNGEN UND TESTS
„Projekt“ zeigt die Quellcodeübersicht, „Sichern“ speichert Programmdateien.
Vor einem Entwurfs-Export entsteht zusätzlich eine solche Sicherung.
„Wiederherstellen“ entpackt eine Version in einen NEUEN Ordner. Dort
KI-Start.cmd starten, nachdem die bisherige Instanz geschlossen wurde.
Keine Sicherung enthält Gewichte, persönliche Datenbank oder Zugangsdaten.
Die Datenbank wird beim Start einer anderen Version weiterverwendet.
Die Sicherung deckt nur die in workshop.py registrierten Projektdateien ab.
Prüfe eigene Änderungen auf private Inhalte, bevor du Dateien weitergibst.

Tests.cmd führt die Tests der aktuellen Version direkt unter Windows aus.
Nur aus einem vertrauenswürdigen Originalordner starten.
„Projekt > Prüfen“ und jeder neue Entwurf prüfen Python-Syntax und
HTML-Feldreferenzen. Für zusätzliche Laufzeittests in einem isolierten
Linux-Container: Docker Desktop mit Linux-Containern starten und einmal
Testumgebung.cmd ausführen. Docker lädt dann mit deiner Bestätigung das
Image python:3.12-slim. Die Tests erhalten eine Dateikopie per stdin,
keine Host-Laufwerke, kein externes Netzwerk und keine persönlichen Daten.
Ohne Docker oder das Image steht ausdrücklich „Keine Laufzeittests“
bzw. „Kein Entwurfscode ausgeführt“ im Ergebnis. Die statisch geprüfte
Kopie lässt sich trotzdem speichern. Bei einem fehlgeschlagenen Test
hält Jarvis den Entwurf zurück. Tests garantieren keine Fehlerfreiheit.
Echte Mikrofon-, GPU- und Windows-Funktionen brauchen einen Praxistest.

Die optionale Nummer 6 lädt Qwen2.5-Coder-14B-Instruct Q4_K_M (8,99 GB).
Auf 32 GB RAM zuerst per CPU testen. Die Modellgewichte allein übersteigen
8 GB VRAM. Die Verarbeitung kann langsamer als mit dem 7B-Modell sein.
https://huggingface.co/Qwen/Qwen2.5-Coder-14B-Instruct-GGUF
https://github.com/OHF-Voice/piper1-gpl
https://huggingface.co/rhasspy/piper-voices/tree/main/de/de_DE/thorsten/high

MIT ECHTER KI STARTEN
Die ZIP enthält die Software, keine Gewichte. Schließe ältere Instanzen.
Entpacke alle Dateien. Starte KI-Start.cmd. Python ab 3.10, Windows x64.
Du brauchst keine Administratorrechte und kein API-Abo.

* Ab Nummer 10 erscheinen bereits erreichbare Modelle auf deinem PC.
  Wenn dein vorhandenes Qwen über Ollama läuft, wähle seine Nummer.
  Prüfe bei fremden Servern, ob diese wirklich lokal rechnen.
* 1 ist die kleine Programmieralternative Qwen2.5-Coder 7B (4,68 GB).
* 2 bis 5 sind Varianten von SC117 Qwen3.8-Flash-Next-GSQ-RCO-abliterated.
  2 spart Platz, 5 nutzt die höchste hier angebotene Quantisierungsstufe.
  Die Angaben in der Auswahl sind Näherungen. Der Start prüft die Summe
  beider Gewichtsdateien online vor der Bestätigung. Arbeite bei knapper
  Hardware erst mit 1. Für SC117 sind Datenmenge, RAM, VRAM, Kontext und
  Laufzeit getrennt zu berücksichtigen. Keine Geschwindigkeitsgarantie.
* Enter wählt CPU, V die Vulkan-Version für passende Grafiktreiber. Der
  GPU-Modus kann zusätzliches RAM benötigen. Die Prüfung misst nur
  System-RAM und freien Speicherplatz. Die Konfiguration nutzt 16384
  Kontexttokens für Text. Bildanalyse braucht einen separaten Vision-Server.
* Die Software fragt Metadaten von Hugging Face ab. Erst JA lädt llama.cpp
  und Gewichte auf deinen PC. Die SHA-256-Prüfung großer Dateien dauert.
  Bei Abbruch dieselbe Auswahl erneut starten. Der letzte Teil wird, soweit
  vom Server unterstützt, fortgesetzt. Nach vollständigem Download sind
  keine neuen Downloads für dieselbe Auswahl erforderlich.
* Die Modellgewichte bleiben in %LOCALAPPDATA%\Jarvis-AI-Test-030\Modelle.
  Um eine andere Platte zu nutzen, vor dem Start in PowerShell im entpackten
  Verzeichnis z. B. $env:JARVIS_MODELS = 'D:\JarvisModelle' setzen und
  danach .\KI-Start.cmd ausführen. Für spätere Starts denselben Pfad nutzen.
* Warte, bis sich der Browser öffnet. Frage im Dialog beispielsweise
  „Wie würdest du meinen Tagesplan verbessern?“ Beende über „Beenden“.
  Beim nächsten Mal wieder KI-Start.cmd nutzen. Start.cmd startet nur
  die Oberfläche und kann einen separat laufenden Server verbinden.

MIT JARVIS AN JARVIS ARBEITEN
1. Wähle oberhalb des Eingabefelds „Code besprechen“ und z. B. index.html.
   Frage „Wie kann ich die Begrüßung persönlicher machen?“ Eine Übersicht, nummerierte
   Ausschnitte aus der gewählten und bis zu drei weiteren Dateien und
   zwei Gesprächspaare gehen an das lokale Modell. Der normale Chat bleibt getrennt.
2. Wechsle zu „Änderung planen“. Beispiel: Ersetze in der Überschrift
   „Willkommen, Master“ durch „Guten Morgen, Master“. Ändere nur den Text.
3. Jarvis zeigt einen Vergleich. Minus markiert alte, Plus neue Zeilen.
   Ein eindeutiger Treffer ist erforderlich. Bei einem Formatfehler versucht
   Jarvis eine zweite Antwort. Vor dem Export laufen die unten genannten Prüfungen. Das ist keine Garantie für Sicherheit oder Funktion.
4. „Testkopie speichern“ schreibt eine eigene ZIP in den angezeigten Ordner.
   Das Original bleibt unverändert. Prüfe neue Programme vor dem Start.
   Wenn du die Kopie startest, nutzt sie standardmäßig dieselbe Datenbank.
   Vor Experimenten Jarvis schließen und die Datenbank separat sichern.
   Kein automatisches Ausführen, Veröffentlichen oder Nachtrainieren.

INTERNET
Wähle „Internet“. Sende nur öffentliche Suchbegriffe oder eine vollständige
HTTPS-Adresse ohne Anmeldedaten. Die Bestätigung zeigt den genauen Text.
Suchbegriffe gehen an DuckDuckGo, bei Bedarf an die deutsche Wikipedia.
Jarvis öffnet bis zu drei Treffer verschiedener Hosts, bei einer direkten
Adresse nur diese Seite und ggf. deren Weiterleitungen. Die Anzeige trennt
Suchauszüge und geladene Seiten. Die Quellenprüfung prüft Nummern und
Herkunft und beauftragt das Modell mit dem Vergleich. Sie beweist keine Fakten.
Die Gegenstelle sieht dabei deine IP-Adresse. Gib keine Geheimnisse ein.
Nur die eingegebene Suchanfrage oder Adresse geht nach außen. Der
Modellserver erhält die Anfrage und Auszüge für eine Zusammenfassung.
Es werden keine Notizen, Aufgaben oder früheren Nachrichten hinzugefügt.
Ohne KI erscheinen verfügbare Auszüge und Links. Keine Anmeldung, kein
JavaScript im Leser, keine Dateidownloads und keine Aktionen auf Webseiten.
Manche Seiten sperren automatisierte Zugriffe. Prüfe Antworten am Original.

QUELLEN
https://github.com/ggml-org/llama.cpp/releases/tag/b13718
https://huggingface.co/SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF
https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF
Die jeweiligen Modelllizenzen gelten zusätzlich. Die Community-Variante
von SC117 garantiert keine bestimmten Antworten oder fehlerfreien Code.

UPDATE VON 0.3 ODER 0.4
Beende die alte Version und entpacke das neue Paket separat. Beide
Versionen verwenden die gleiche Testdatenbank. 0.5.0 ergänzt Tabellen für
Einstellungen und Gesprächsverlauf. Version 0.2.0 bleibt getrennt.

START OHNE MODELL-DOWNLOAD
1. Windows Explorer öffnen und die ZIP-Datei mit „Alle extrahieren“ entpacken.
2. Start.cmd doppelt anklicken. Das schwarze Fenster bleibt als lokaler
   Server offen. Jarvis öffnet sich im Standardbrowser. Empfohlen sind
   Chrome oder Edge und das bereits für 0.2.0 verwendete Python ab 3.10.
3. Falls sich kein Tab öffnet, kopiere die vollständige lokale Adresse
   aus dem schwarzen Fenster in deinen Browser. Die Adresse enthält den
   Sitzungsschlüssel. Teile sie nicht und poste davon kein Foto.
4. Zum Ausschalten oben „Beenden“ anklicken. Wenn nur der Tab geschlossen
   wurde, beende den Server mit Strg+C im schwarzen Fenster.

ERSTE MINUTE OHNE KI-MODELL
Schreibe im Dialog jeweils eine Zeile und drücke Enter.

Hallo Jarvis
Notiere PC überprüfen und dann zeige offene Aufgaben
Klicke jetzt auf „Ausführen“. Schau unter „Aufgaben“ nach.
Merke dir: Ich bevorzuge kurze Antworten
Was hast du dir gemerkt?
Öffne den Rechner

Unter „Aufgaben“ schaltet ein Klick zwischen offen und erledigt um.
Neue Einträge in den Ansichten „Aufgaben“ und „Gedächtnis“ werden sofort
gespeichert. Im Dialog funktionieren auch die alten Befehle wie liste,
+ Text und fertig 1. Diese Einzelbefehle wirken sofort. Mehrstufige
Aufträge zeigen eine Vorschau. Die Windows-Schaltflächen links starten
direkt Rechner, Editor oder Explorer. Freie Shell-Befehle sind ausgeschlossen.
Ohne Modell erkennt Jarvis feste Formulierungen. „Hilfe“ zeigt Beispiele.

ERINNERUNGEN UND TAGESÜBERSICHT
Diese Funktionen laufen im Browser ohne KI. Pro Zeile ein Beispiel.

Erinnere mich in 10 Minuten an die Pause
Erinnere mich morgen um 9:15 Uhr an den Einkauf
Erinnere mich um 18 Uhr an Sport
Was steht heute an?

Die Erinnerung wird sofort gespeichert. Ohne Datum gilt die nächste
passende Uhrzeit. Mit „heute“ muss die Uhrzeit noch bevorstehen.
„Erinnere mich an ...“ ohne Zeitangabe bleibt wie bisher eine Aufgabe.
Über „Erinnerungen“ oben kannst du ein Datum und eine Uhrzeit eingeben.
Fällige Einträge lassen sich dort erledigen oder um 10 Minuten verschieben.
„Mein Tag“ zeigt offene Aufgaben und heutige oder verpasste Erinnerungen.

Das Browserfenster muss geöffnet bleiben. Es gibt keinen Windows-Dienst
und keine Benachrichtigung bei geschlossenem Programm. Ein fälliger
Eintrag erscheint im Tab. Bei aktivem Vorlesen und verfügbarer deutscher
Stimme sagt Jarvis zusätzlich, dass eine Erinnerung fällig ist. In einem
inaktiven Tab kann der Browser die Anzeige verzögern. Bei einem Neustart
zeigt Jarvis verpasste Einträge wieder an. Die Funktion ist für gewöhnliche
Alltagserinnerungen gedacht.

LOKALE KI UND QWEN
Es ist kein KI-Modell enthalten. Starte zuerst deinen lokalen Modellserver.
Bei bereits installiertem Ollama mit einem lokalen Modell öffne die
Ollama-App. Prüfe bei Bedarf in PowerShell mit ollama list, ob ein Modell
vorhanden ist. Auch ein kompatibler llama.cpp- oder LM-Studio-Server
auf diesem PC ist möglich. Ollama ist keine Voraussetzung.
1. „Modell“ und dann „Modelle suchen“ wählen. Jarvis fragt /v1/models auf
   127.0.0.1 ab. Die Standardports sind 11434, 8080 und 1234.
2. Modell anklicken, „Verbindung testen“ und danach „Speichern“ wählen. Falls dein Server keine Liste liefert,
   Port und tatsächlichen Modellnamen eintragen. Erwartet wird ein lokaler
   Server mit /v1/chat/completions ohne API-Schlüssel.
   Der Test sendet nur die feste Frage „Antworte kurz mit OK.“ und keine
   persönlichen Inhalte. Der erste Modellstart kann bis zu 600 Sekunden dauern.
3. Stelle im Dialog eine freie Frage, etwa „Erkläre mir ein Relais“.
   Wähle zum Abschalten einen leeren Modellnamen und speichere erneut.
4. „ki-auftrag Notiere Milch und zeige die Liste“ erwartet einen JSON-Plan
   vom Modell. Prüfe die Vorschau. Bei Fehlern verwende die Offline-Variante
   „auftrag Notiere Milch und dann zeige offene Aufgaben“.
   „plan“ sendet alle offenen Aufgaben an das ausgewählte Modell.

SPRACHE UND BILDER
„Mikrofon“ startet eine einzelne lokale Windows-Spracherkennung über
Windows PowerShell und System.Speech. Diktiere nach dem Klick einen Satz,
warte auf den Entwurf und prüfe ihn vor dem Senden. Das Diktat ersetzt
den Inhalt des Eingabefeldes. Es gibt kein dauerhaftes Mithören.
Voraussetzung ist ein installiertes kompatibles deutsches Spracherkennungspaket
sowie ein freigegebenes Mikrofon. Bei Problemen kannst du weiter tippen.
„Vorlesen“ setzt eine lokale deutsche Stimme im Browser voraus.
„Bildschirm“ nimmt nach deiner Auswahl ein Einzelbild auf und beendet
die Freigabe. „Bild“ lädt eine Bilddatei. Prüfe die Vorschau und entferne
private Inhalte vorab. Erst beim Senden geht das Bild an das Modell.
Dafür ist ein Modell mit Bildverständnis erforderlich. Ein reines Textmodell
genügt dafür nicht. Kamera und automatische Bildschirmüberwachung sind aus
dieser Testversion ausgeschlossen.

DATEN UND TESTS
Dialog und Aufgaben nutzen einen Server auf dem eigenen PC. Ein lokaler Modellserver
kann Anfragen weiterleiten oder protokollieren. Verwende ein echtes lokales
Modell und einen vertrauenswürdigen Server. Installiere keine Cloud-Modelle
für private Daten. Aufgaben, Notizen und die Modellwahl liegen unverschlüsselt
in %LOCALAPPDATA%\Jarvis-AI-Test-030\tasks.sqlite3. Die Daten von 0.2.0
bleiben getrennt. Es gibt keinen automatischen Upload zu GitHub.
Bei freien Fragen gehen bis zu sechs vorherige Gesprächspaare an den Server.
„Dialog leeren“ verwirft den Verlauf und die Vorschau. Notizen werden nur
über das Häkchen einmalig mitgesendet (höchstens die letzten zehn).
Fragen mit Notizen oder Bild werden nicht in den Modellverlauf übernommen.
Für den ersten Test bitte Beispieldaten verwenden.

Konsole.cmd startet die bisherige Befehlsoberfläche mit der neuen Testdatenbank.
Die Konsole nutzt JARVIS_PORT und JARVIS_MODEL unabhängig von der Oberfläche.
Tests im entpackten Ordner über python -m unittest -v starten.
Die Entwicklung basiert auf Jarvis-AI 0.2.0. Keine fremden Assistenten,
Modellgewichte oder Sprachdateien wurden mitgeliefert.
