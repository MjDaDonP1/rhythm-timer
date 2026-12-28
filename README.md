# ⏱ Rhythm Timer

**Ein Timer, der dich nicht einfach losschickt.** Du stellst ein, wie lange ein Durchgang gehen soll,
und er holt dich jedes Mal mit einem kurzen Aufwärmspiel ab. Danach läuft die Zeit, beim Wechsel in die
Pause vibriert das Handy, und am Ende sagt er dir, dass du es geschafft hast.

Offline, ohne Werbung und ohne Konto. Für Android, Windows, Linux und im Browser.

![Rhythm Timer: Menü, Zeiteinstellung, Aufwärmspiel, Countdown und Abschluss](docs/screenshots.png)

© 2026 Marvin Jaenich (ColdFro Games) · [coldfrogames.online](https://coldfrogames.online) · Lizenz: GPL-3.0

---

## Herunterladen

| | |
|---|---|
| **Android-App** | [RhythmTimer.apk](../../releases/latest/download/RhythmTimer.apk) |
| **Windows 10/11** | [RhythmTimer-Windows.exe](../../releases/latest/download/RhythmTimer-Windows.exe), Doppelklick, keine Installation |
| **Ubuntu, Mint, Debian** | [RhythmTimer-Linux.deb](../../releases/latest/download/RhythmTimer-Linux.deb), dann `sudo apt install ./RhythmTimer-Linux.deb` |
| **Anderes Linux, Mac** | [RhythmTimer.html](../../releases/latest/download/RhythmTimer.html) herunterladen und mit dem Browser öffnen |
| **Im Browser** | [Rhythm Timer öffnen](https://coldfrogames.online/tools/rhythm-timer/), nichts installieren |

**Windows warnt beim ersten Start**, weil das Programm nicht kostenpflichtig zertifiziert ist:
**Weitere Informationen → Trotzdem ausführen**. Das Programm nutzt Microsoft Edge WebView2. In Windows 11 ist es
enthalten, in Windows 10 fast immer. Fehlt es, zeigt Rhythm Timer dir die Download-Seite von Microsoft.

### Auf Android installieren

1. Die APK auf dem Handy herunterladen.
2. Datei antippen. Android fragt, ob dein Browser Apps installieren darf: einmal erlauben.
3. **Installieren** tippen und die App öffnen.

Die Rückfrage kommt, weil die App nicht aus dem Play Store stammt. Rhythm Timer braucht nur
zwei Berechtigungen: **Vibration** (für das Signal) und **Bildschirm anlassen** (damit die Zeit
sichtbar bleibt). Eine Internetberechtigung hat die App nicht.

**Update von einer älteren Version:** Einfach die neue APK drüber installieren. Deine Historie bleibt erhalten.

---

## Die vier Modi

Die Zeiten sind Vorschläge. Vor jedem Start kannst du sie ändern.

| Modus | Vorschlag | Aufwärmen | Gut für |
|---|---|---|---|
| 🔔 **Pareto** | 20 min Arbeit → 3 min Pause | Motivationssätze fliegen durchs Bild (20 s) | Lernen, Schreiben, Aufräumen, alles, wofür man sich überwinden muss |
| 📚 **Lesen** | 60 min Lesen → 5 min Pause | Folge der Spinne mit den Augen (20 s) | Bücher, lange Texte, tiefes Arbeiten |
| 🧘 **Meditation** | 7 min am Stück | keins | Kurz runterkommen: 7 s einatmen, 2 s halten, 5 s ausatmen |
| 💪 **Training** | 2 min Intervall → 3 min Pause | Atemübung 5 s ein, 4 s aus, 3 Runden (27 s) | Kraft- und Intervalltraining, Sprints |

## So läuft eine Sitzung ab

1. **Modus wählen und Zeit einstellen.** Arbeitszeit und Pause, von 10 Sekunden bis 4 Stunden. Pause 0
   heißt: keine Pause. Der Timer merkt sich deine Zeiten für jeden Modus.
2. **Hinlegen.** Ein großer Countdown zählt von 7 auf 0. Zeit, das Handy wegzulegen.
3. **Aufwärmen.** Das kurze Spiel bringt den Kopf an. Wer schon bereit ist, tippt **⏭ Überspringen**.
4. **3, 2, 1.** Ein kurzer Countdown, dann geht es los.
5. **Arbeitsphase.** Die Zeit läuft in Grün herunter.
6. **Pause.** Das Handy vibriert kurz, die Anzeige wird gelb.
7. **Geschafft.** Langes Vibrieren und der Bildschirm „Du hast es geschafft! 🙂“.
   - **▶ Weiter** startet den nächsten Durchgang mit denselben Zeiten, und zwar wieder mit dem
     Aufwärmspiel von vorn. Der Zähler läuft weiter.
   - **☰ Menü** bringt dich zurück zur Auswahl.

### Knöpfe während der Sitzung

| Knopf | Was passiert |
|---|---|
| **⏸ Pause / ▶ Weiter** | Hält die Zeit an und setzt sie fort. Pausierte Zeit wird nicht mitgezählt. |
| **⏹ Stopp** | Bricht nach einer Rückfrage ab. Der Durchgang kommt als **Abbruch** in die Historie. |
| **✕ Beenden** (oben rechts) | Schließt die App ganz. Eine laufende Sitzung zählt dann als Abbruch. |
| **Zurück-Taste** | Fragt vorher nach, statt die App einfach wegzuwischen. Im Menü fragt sie, ob du beenden willst. |

## Historie

Über **📊 Historie** im Menü siehst du:

- **Gesamtdauer**: wie lange du insgesamt im Timer warst
- **Am häufigsten**: deinen Lieblingsmodus
- **Abgebrochen / Abgeschlossen**: wie oft du durchgezogen hast
- darunter die **letzten 30 Sitzungen** mit Datum, Modus, Dauer und ✓ oder ✕

Gespeichert werden die letzten 200 Sitzungen, und zwar nur auf deinem Gerät. Mit
**🗑 Verlauf löschen** fängst du wieder bei null an. Deine eingestellten Zeiten bleiben dabei erhalten.

## Tipps

- **Lass die App offen.** Der Bildschirm bleibt dafür automatisch an. Nur so kommt das
  Vibrationssignal zuverlässig pünktlich.
- **Hast du das Handy trotzdem gesperrt?** Kein Problem: Rhythm Timer rechnet mit der echten
  Uhrzeit. Nach dem Entsperren stimmt die Anzeige, und verpasste Phasen werden nachgeholt.
- **Nicht überspringen, wenn's schwerfällt.** Das Aufwärmspiel ist genau für die Tage gedacht,
  an denen man nicht anfangen will.
- **Mit „Weiter“ Serien bauen.** Drei Pareto-Durchgänge hintereinander sind gut eine Stunde.
  Beim Training atmest du vor jedem Intervall wieder dreimal durch.
- **Lautlos-Modus:** Ist die Vibration im System abgeschaltet, kommt auch kein Signal.

## Häufige Fragen

**Läuft der Timer im Hintergrund weiter?**
Die Zeit stimmt immer, weil sie aus der Uhrzeit berechnet wird. Das Vibrationssignal ist aber
nur sicher, solange die App im Vordergrund offen ist.

**Werden Daten verschickt?**
Der Timer verschickt nichts. Zeiten und Historie liegen nur auf deinem Gerät, im Browser nur in deinem
Browser, und die Android-App hat gar keine Internetberechtigung. Eine Einschränkung gibt es unter Windows:
Das WebView2 gehört zu Windows und kann wie der Browser Edge
[Diagnosedaten an Microsoft senden](https://learn.microsoft.com/microsoft-edge/webview2/concepts/data-privacy).
Wie viele, stellst du in Windows unter **Datenschutz und Sicherheit → Diagnose und Feedback** ein. Wer das nicht
möchte, nimmt `RhythmTimer.html` im eigenen Browser.

**Warum fehlt im Browser der Beenden-Knopf?**
Ein Browser-Tab lässt sich nicht per Knopf schließen. Schließ einfach den Tab.

---

## Für Entwickler

```
rhythm-timer/
├── assets/               die komplette App (index.html), läuft so im Browser
├── desktop/windows/      Hülle für Windows (C#, WebView2), build.ps1 baut die EXE
├── desktop/linux/        Hülle für Linux (Python, WebKitGTK), build.sh baut das DEB
├── src/…/MainActivity.java  WebView-Hülle: Vollbild, Speicher, Vibration, Beenden
├── res/                  App-Icon in 5 Auflösungen, Theme
├── AndroidManifest.xml
├── build.sh              baut die APK ohne Android Studio und ohne Gradle
├── tests/run_tests.py    automatischer Funktionstest im Browser
└── docs/                 Screenshots, Icon und Normen
```

**Bauen** (Ubuntu, Linux Mint, Debian, WSL):

```sh
sudo apt install aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 ecj default-jdk
RT_KEYSTORE=~/keys/rt.keystore ./build.sh      # Ergebnis: out/RhythmTimer.apk
```

Der Signierschlüssel liegt aus gutem Grund nicht im Repo. Für eigene Builds erzeugst du dir einen:
`keytool -genkeypair -keystore ~/keys/rt.keystore -alias rt -keyalg RSA -keysize 2048 -validity 10000`

**Windows** (braucht kein Visual Studio, der Compiler steckt in Windows):

```powershell
powershell -ExecutionPolicy Bypass -File desktop\windows\build.ps1   # Ergebnis: out\RhythmTimer-Windows.exe
```

**Linux** (Ubuntu, Linux Mint, Debian):

```sh
sh desktop/linux/build.sh      # Ergebnis: out/RhythmTimer-Linux.deb
```

Beide zeigen dieselbe `assets/index.html`. Die Versionsnummer lesen sie von dort.

**Testen** (spult die Uhr vor und prüft alle Modi, Pause, Stopp, Historie und das Layout):

```sh
pip install playwright && playwright install chromium
python3 tests/run_tests.py assets/index.html
```

## Lizenz

Copyright © 2026 Marvin Jaenich (ColdFro Games)

Rhythm Timer ist freie Software unter der **GNU General Public License v3.0 oder später**
(siehe [LICENSE](LICENSE)). Du darfst die App nutzen, weitergeben und verändern. Wenn du sie
weitergibst, auch verändert, muss sie unter derselben Lizenz bleiben und den Quellcode
mitliefern. Zu Name und Figur gelten die Zusatzbedingungen in [NOTICE.md](NOTICE.md).

## Herausgeber

<img src="docs/normen.png" width="96" align="left" alt="Normen, die Pixelfigur von ColdFro Games">

**ColdFro Games** · Marvin Jaenich, Aalen<br>
[hello@coldfrogames.online](mailto:hello@coldfrogames.online) · [coldfrogames.online](https://coldfrogames.online)<br>
[Impressum](https://coldfrogames.online/impressum.html) · [Datenschutz](https://coldfrogames.online/datenschutz.html)
