# Änderungen

## 1.3 (17.12.2026)

**Behoben**
- Historie: Die letzte Phase jeder abgeschlossenen Sitzung wurde doppelt gezählt (Meditation stand mit 14 statt 7 min drin, Pareto mit 26 statt 23 min). Einträge aus Version 1.2 sind deshalb zu lang; wer saubere Zahlen will, löscht den Verlauf einmal.
- Nach dem Entsperren des Handys begann die Pause immer mit voller Länge, auch wenn die Arbeitsphase längst vorbei war. Verpasste Zeit wird jetzt korrekt nachgeholt.
- Lesen-Aufwärmspiel: Die Spinne sprang mit der Zeit immer heftiger vor und zurück. Sie läuft jetzt gleichmäßig mit wechselndem Tempo.
- Vibration läuft in der App jetzt direkt über Android statt über die Browser-Schnittstelle der WebView.
- Kleine Displays: Der Beenden-Knopf überdeckte den Titel im Menü und in der Historie.
- Im Browser wird der Beenden-Knopf ausgeblendet, weil ein Tab sich nicht per Skript schließen lässt.

**Neu**
- Copyright-Vermerk „© 2026 ColdFro Games · v1.3“ im Menü
- Lizenz GPL-3.0-or-later, README, automatischer Funktionstest
- `build.sh` enthält kein Passwort mehr; der Keystore liegt außerhalb des Repos

## 1.2 (26.09.2026)
- Alarm „Du hast es geschafft!“, Historie, Vollbild ohne Leisten, Beenden-Knopf, Zurück-Taste mit Rückfrage

## 1.1
- Dunkelgrünes Design, Meditation als vierter Modus, Anzeige nur Minuten und Sekunden

## 1.0
- Erste Version: Pareto, Lesen, Training mit Aufwärmspielen
