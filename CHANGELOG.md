# Änderungen

## 1.5.2 (28.12.2026)

**Geändert**
- Windows: 1 MB statt 103 MB. Das Programm nutzt jetzt das WebView2, das Windows schon mitbringt, statt eines eigenen Browsers
- Linux: unter 0,1 MB statt 99 MB. Das Paket nutzt WebKitGTK aus dem System und läuft jetzt auf allen Prozessoren
- Rechner und Bildschirm bleiben nur noch während einer Sitzung wach, nicht mehr die ganze Zeit
- Info: Hinweis, dass WebView2 unter Windows Diagnosedaten an Microsoft senden kann

**Entfernt**
- AppImage. Für andere Linux-Systeme gibt es `RhythmTimer.html`, die in jedem Browser läuft

## 1.5.1 (28.12.2026)

**Neu**
- „Info & Impressum“ im Menü: Herausgeber, Version, Lizenz, Datenschutz und ein Hinweis zu den Atemübungen
- Herausgeber und Copyright stehen auch in den Eigenschaften der Windows- und Linux-Programme

## 1.5 (28.12.2026)

**Neu**
- Vor jedem Start fragt der Timer, wie lange ein Durchgang gehen soll. Arbeitszeit und Pause sind frei einstellbar und werden für jeden Modus gemerkt
- 3-Sekunden-Countdown zwischen Aufwärmspiel und Start der Zeit
- Mit „Weiter“ beginnt jeder neue Durchgang wieder mit dem Aufwärmspiel, beim Training also mit der Atemübung. Vorher lief sofort die Zeit

**Geändert**
- Downloads heißen bei jeder Version gleich, damit Links auf die neueste Version gültig bleiben
- Beim Abbrechen während Countdown oder Aufwärmspiel steht nicht mehr fälschlich da, dass ein Eintrag in die Historie kommt

## 1.4 (23.12.2026)

**Neu**
- Programme für Windows und Linux
- Web-Version lässt sich installieren und läuft nach dem ersten Besuch ohne Internet
- Signalton beim Phasenwechsel und am Ende, überall wo das Gerät nicht über die App vibriert
- Im Browser bleibt der Bildschirm während einer Sitzung an (wenn der Browser das unterstützt)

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
