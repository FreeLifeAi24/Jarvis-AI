# Jarvis-AI 0.5.0

Deutschsprachiger Assistent für Windows mit lokaler Modellanbindung, Sprachsteuerung, Aufgabenverwaltung und Codeanalyse. Diese Version ist eine Testversion.

## Schnellstart

1. Installiere Python ab 3.10 für Windows x64 und entpacke den Quellcode vollständig.
2. Öffne `KI-Start.cmd` und wähle ein vorhandenes Modell oder eine Downloadoption. Mit `Start.cmd` öffnest du die lokale Oberfläche ohne Modelldownload.
3. Optional installiert `Stimme.cmd` die deutsche Piper-Stimme. Du kannst sie unter „Stimme“ ausprobieren.

[Ausführliche Anleitung, Modellgrößen und Datenschutz](README.txt)

## Tests und Änderungen

`Tests.cmd` führt die Tests direkt in deinem Projektordner aus. Nutze das nur bei vertrauenswürdigem Code. Die Oberfläche prüft Entwürfe statisch und kann sie mit Docker in einem separaten Container testen. Vor dem Export einer Testkopie sichert Jarvis die registrierten Programmdateien. Aufgaben und Gesprächsdaten sind in dieser Sicherung nicht enthalten.

## Datenschutz

Das Gesprächsarchiv ist anfangs ausgeschaltet. Lokale Daten liegen unverschlüsselt im Windows-Benutzerprofil. Die Internetsuche übermittelt bestätigte Suchanfragen an externe Anbieter. Verwende für private Eingaben einen lokalen Modellserver, der Anfragen nicht weiterleitet.

## Lizenz

[MIT](LICENSE). Modelle und separat installierte Komponenten haben eigene Lizenzbedingungen.
