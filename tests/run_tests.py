"""Automatischer Funktionstest für Rhythm Timer (headless Chrome, vorgespulte Uhr).
Copyright (C) 2026 Marvin Jaenich (ColdFro Games) · SPDX-License-Identifier: GPL-3.0-or-later
Aufruf: python3 tests/run_tests.py assets/index.html [screenshot-ordner]
Die Gruppen sind unabhängig und laufen gleichzeitig, jede in einem eigenen Browser.
"""
import sys, json, pathlib, re
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright

HTML = pathlib.Path(sys.argv[1]).resolve().as_uri() if len(sys.argv) > 1 else ""
SHOTS = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
results = []

# Android-Brücke nachbauen, damit Speicher, Vibration und Beenden mitgeloggt werden
ANDROID_MOCK = """
window.__log = {vib: [], exit: 0};
window.__store = '';
window.Android = {
  load: function(){ return window.__store; },
  save: function(s){ window.__store = s; },
  exitApp: function(){ window.__log.exit++; },
  vibrate: function(p){ window.__log.vib.push('native:' + p); }
};
navigator.vibrate = function(p){ window.__log.vib.push('web:' + JSON.stringify(p)); return true; };
"""
BROWSER_MOCK = "window.__log={vib:[],exit:0}; navigator.vibrate=function(p){window.__log.vib.push('web:'+JSON.stringify(p));return true;};"

# Schreibt mit, bei welcher Spielzeit ein Aufwärmspiel gerade steht
GAME_SPY = """window.__game=[];['drawMotivationGame','drawSpider','drawBreathing'].forEach(function(n){
  var o=window[n]; window[n]=function(c,w,h,e){window.__game.push([n,e]);return o.apply(this,arguments);};});0"""

def check(name, cond, detail=""):
    results.append((name, bool(cond), str(detail)))

def new_page(browser, android=True, size=(412, 915)):
    ctx = browser.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=1)
    page = ctx.new_page()
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.clock.install(time=1_766_000_000_000)
    page.add_init_script(ANDROID_MOCK if android else BROWSER_MOCK)
    page.goto(HTML)
    return page, errors

def tick(page, seconds):
    """Uhr vorspulen, Intervalle feuern dabei normal."""
    page.clock.run_for(int(seconds * 1000))

def active(page):
    return page.evaluate("document.querySelector('.screen.active').id")

def text(page, sel):
    return page.inner_text(sel).strip()

def history(page):
    raw = page.evaluate("window.__store || localStorage.getItem('rt_history') || ''")
    return json.loads(raw)["sessions"] if raw else []

def shot(page, name):
    if SHOTS:
        SHOTS.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(SHOTS / f"{name}.png"))

def set_time(page, field, minutes, seconds=0):
    page.fill(f"#{field}Min", str(minutes))
    page.fill(f"#{field}Sec", str(seconds))
    page.dispatch_event(f"#{field}Sec", "change")

def start(page, mode, work=None, pause=None):
    """Modus wählen, Zeiten einstellen, 7er-Countdown abwarten."""
    page.click(f"#mainScreen >> text={mode}")
    if work: set_time(page, "work", *work)
    if pause: set_time(page, "pause", *pause)
    page.click("#setupGo")
    tick(page, 8.5)

def skip(page):
    """Aufwärmspiel überspringen und den 3-Sekunden-Countdown abwarten."""
    page.click("text=Überspringen")
    tick(page, 3)

# ---------------------------------------------------------------- Gruppen

def meditation(browser):
    page, err = new_page(browser)
    shot(page, "01_menu")
    page.click("#mainScreen >> text=Meditation")
    check("Meditation: fragt zuerst nach der Zeit", active(page) == "setupScreen", active(page))
    check("Meditation: Vorschlag 7 min", page.input_value("#workMin") == "7", page.input_value("#workMin"))
    check("Meditation: keine Pausenzeile", not page.is_visible("#pauseRow"))
    page.click("#setupGo")
    check("Meditation: Countdown startet", active(page) == "countdownScreen" and text(page, "#countdownNumber") == "7")
    tick(page, 8.5)
    check("Meditation: ohne Warmup direkt Timer", active(page) == "timerScreen", active(page))
    check("Meditation: zeigt 07:00", text(page, "#timeDisplay") in ("07:00", "06:59"), text(page, "#timeDisplay"))
    tick(page, 3)
    check("Meditation: Atemkreis aktiv", page.is_visible("#breathBox"))
    check("Meditation: Phase EINATMEN nach 3 s", text(page, "#breathText") == "EINATMEN", text(page, "#breathText"))
    tick(page, 5)
    check("Meditation: Phase HALTEN nach 8 s", text(page, "#breathText") == "HALTEN", text(page, "#breathText"))
    shot(page, "02_meditation")
    tick(page, 420)
    check("Meditation: Abschluss-Bildschirm", active(page) == "doneScreen", active(page))
    h = history(page)
    check("Meditation: Historie 1 Eintrag, 420 s", len(h) == 1 and h[0]["c"] == 1 and h[0]["s"] == 420, h)
    vib = page.evaluate("window.__log.vib")
    check("Meditation: Alarm vibriert", any("500" in v for v in vib), vib)
    shot(page, "03_geschafft")
    page.click("#doneScreen >> text=Weiter")
    check("Meditation: Weiter zeigt den 3er-Countdown", active(page) == "countdownScreen" and text(page, "#countdownNumber") == "3")
    tick(page, 3)
    check("Meditation: danach läuft der Timer wieder", active(page) == "timerScreen" and page.is_visible("#breathBox"))
    check("Meditation: keine JS-Fehler", not err, err)

def pareto(browser):
    page, err = new_page(browser)
    page.evaluate(GAME_SPY)
    start(page, "Pareto")
    check("Pareto: Warmup läuft", active(page) == "warmupScreen", active(page))
    tick(page, 5)
    shot(page, "04_warmup_texte")
    tick(page, 14.8)
    check("Pareto: nach 20 s Warmup kommt der 3er-Countdown", active(page) == "countdownScreen", active(page))
    check("Pareto: Countdown beginnt bei 3", text(page, "#countdownNumber") == "3", text(page, "#countdownNumber"))
    shot(page, "05_countdown3")
    tick(page, 1)
    check("Pareto: dann 2", text(page, "#countdownNumber") == "2", text(page, "#countdownNumber"))
    tick(page, 1)
    check("Pareto: dann 1", text(page, "#countdownNumber") == "1", text(page, "#countdownNumber"))
    tick(page, 1)
    check("Pareto: nach 3 s läuft der Timer", active(page) == "timerScreen", active(page))
    check("Pareto: Timer beginnt voll bei 20:00", text(page, "#timeDisplay") in ("20:00", "19:59"), text(page, "#timeDisplay"))
    tick(page, 20 * 60)
    check("Pareto: Pause-Phase", text(page, "#statusText") == "Pause", text(page, "#statusText"))
    check("Pareto: Vibration beim Wechsel", len(page.evaluate("window.__log.vib")) >= 1)
    shot(page, "06_pause")
    tick(page, 3 * 60 + 1)
    check("Pareto: fertig nach Pause", active(page) == "doneScreen", active(page))
    h = history(page)
    check("Pareto: Historie-Dauer = 1380 s", h and h[-1]["s"] == 1380, h)
    page.evaluate("window.__game=[];0")
    page.click("#doneScreen >> text=Weiter")
    tick(page, 0.3)
    game = page.evaluate("window.__game")
    check("Pareto: Weiter startet das Aufwärmspiel", active(page) == "warmupScreen", active(page))
    check("Pareto: Aufwärmspiel beginnt wieder bei 0", game and game[0][0] == "drawMotivationGame" and game[0][1] < 0.2, game[:1])
    skip(page)
    check("Pareto: 2. Durchgang läuft mit 20:00", active(page) == "timerScreen" and text(page, "#timeDisplay") in ("20:00", "19:59"))
    check("Pareto: Durchgangszähler steht bei 1", "1" in text(page, "#cyclesDisplay"), text(page, "#cyclesDisplay"))
    check("Pareto: keine JS-Fehler", not err, err)

def training_eigene_zeit(browser):
    page, err = new_page(browser)
    page.evaluate(GAME_SPY)
    start(page, "Training", work=(1, 30), pause=(0, 45))
    for runde in (1, 2, 3):
        game = page.evaluate("window.__game")
        check(f"Training Runde {runde}: beginnt mit der Atemübung bei 0", active(page) == "warmupScreen"
              and game and game[0][0] == "drawBreathing" and game[0][1] < 0.2, (active(page), game[:1]))
        if runde == 2: shot(page, "07_training_runde2")
        tick(page, 27)   # volle Atemübung, nicht übersprungen
        check(f"Training Runde {runde}: danach 3er-Countdown", active(page) == "countdownScreen", active(page))
        tick(page, 3)
        check(f"Training Runde {runde}: eigene Zeit 1:30", text(page, "#timeDisplay") in ("01:30", "01:29"), text(page, "#timeDisplay"))
        tick(page, 90)
        check(f"Training Runde {runde}: eigene Pause 0:45", text(page, "#statusText") == "Pause"
              and text(page, "#timeDisplay") in ("00:45", "00:44"), (text(page, "#statusText"), text(page, "#timeDisplay")))
        tick(page, 45.5)
        check(f"Training Runde {runde}: fertig", active(page) == "doneScreen" and text(page, "#doneSub") == f"Training · Durchgang {runde}", text(page, "#doneSub"))
        page.evaluate("window.__game=[];0")
        page.click("#doneScreen >> text=Weiter")
        tick(page, 0.3)
    h = history(page)
    check("Training: 3 Einträge zu je 135 s", [e["s"] for e in h] == [135] * 3, h)
    # Abbruch im Aufwärmspiel der 4. Runde darf nichts mitschreiben
    page.evaluate("window.onAndroidBack()")
    check("Abbruch im Aufwärmspiel: kein falscher Historie-Hinweis", "Historie" not in text(page, "#overlayText"), text(page, "#overlayText"))
    page.click("#overlayYes")
    tick(page, 40)
    check("Abbruch im Aufwärmspiel: bleibt im Menü, kein Eintrag", active(page) == "mainScreen" and len(history(page)) == 3, active(page))
    check("Menü zeigt die eigene Zeit", text(page, "#sub-training") == "1 min 30 s Intervall · 45 s Pause", text(page, "#sub-training"))
    check("Training: keine JS-Fehler", not err, err)

def pause_stopp_sprung(browser):
    page, err = new_page(browser)
    start(page, "Training")
    skip(page)
    check("Training: Überspringen führt über den Countdown zum Timer", active(page) == "timerScreen", active(page))
    tick(page, 30)
    before = text(page, "#timeDisplay")
    page.click("#pauseBtn")
    tick(page, 90)
    after = text(page, "#timeDisplay")
    check("Pause: Zeit steht still", before == after, f"{before} -> {after}")
    page.click("#pauseBtn")
    tick(page, 10)
    check("Pause: läuft danach weiter", text(page, "#timeDisplay") in ("01:21", "01:20", "01:19"), text(page, "#timeDisplay"))
    page.click("#timerScreen >> text=Stopp")
    check("Stopp: Hinweis auf die Historie", "Historie" in text(page, "#overlayText"))
    page.click("#overlayYes")
    check("Stopp: zurück im Menü", active(page) == "mainScreen")
    h = history(page)
    check("Stopp: als Abbruch gespeichert, 40 s", h and h[-1]["c"] == 0 and h[-1]["s"] == 40, h)
    page.click("#mainScreen >> text=Historie")
    check("Historie: Abbruch angezeigt", text(page, "#histAborted") == "1", text(page, "#histAborted"))
    shot(page, "08_historie")

    # Gesperrtes Handy: Uhr springt auf einmal
    page, err2 = new_page(browser)
    start(page, "Training")
    skip(page)
    page.clock.fast_forward(4 * 60 * 1000)
    tick(page, 0.5)
    check("Sprung 4 min: in Pause mit ca. 1:00 Rest", text(page, "#statusText") == "Pause"
          and text(page, "#timeDisplay") in ("01:00", "00:59"), (text(page, "#statusText"), text(page, "#timeDisplay")))
    page.clock.fast_forward(10 * 60 * 1000)
    tick(page, 0.5)
    check("Sprung 10 min: Durchgang fertig", active(page) == "doneScreen", active(page))
    h = history(page)
    check("Sprung: Historie-Dauer = 300 s", h and h[-1]["s"] == 300, h)

    # Zurück-Taste und Beenden
    page.evaluate("window.onAndroidBack()")
    page.click("#mainScreen >> text=Lesen")
    page.evaluate("window.onAndroidBack()")
    check("Zurück in der Zeiteinstellung führt ins Menü", active(page) == "mainScreen", active(page))
    page.evaluate("window.onAndroidBack()")
    check("Zurück im Menü fragt nach Beenden", page.is_visible("#overlay"))
    page.click("#overlayYes")
    check("Beenden ruft Android.exitApp", page.evaluate("window.__log.exit") == 1)
    check("Pause/Stopp/Sprung: keine JS-Fehler", not err and not err2, err + err2)

def zeiteinstellung(browser):
    page, err = new_page(browser, android=False)
    page.click("#mainScreen >> text=Pareto")
    check("Einstellung: Summe 23 min", text(page, "#setupTotal") == "Ein Durchgang: 23 min", text(page, "#setupTotal"))
    page.click("[aria-label='länger']")
    check("Einstellung: Plus = +1 min", page.input_value("#workMin") == "21", page.input_value("#workMin"))
    page.click("[aria-label='kürzer']"); page.click("[aria-label='kürzer']")
    check("Einstellung: Minus = -1 min", page.input_value("#workMin") == "19", page.input_value("#workMin"))
    set_time(page, "work", 0, 0)
    check("Einstellung: 0 s wird abgelehnt", page.is_disabled("#setupGo") and "mindestens" in text(page, "#setupTotal"), text(page, "#setupTotal"))
    set_time(page, "work", 999)
    check("Einstellung: 999 min wird abgelehnt", page.is_disabled("#setupGo") and "Höchstens" in text(page, "#setupTotal"), text(page, "#setupTotal"))
    set_time(page, "work", "", "")
    check("Einstellung: leeres Feld wird abgelehnt", page.is_disabled("#setupGo"))
    set_time(page, "work", 0, 90)
    check("Einstellung: 90 s wird zu 1:30", (page.input_value("#workMin"), page.input_value("#workSec")) == ("1", "30"))
    for _ in range(4): page.click("[aria-label='Pause kürzer']")
    check("Einstellung: Pause geht bis 0", (page.input_value("#pauseMin"), page.input_value("#pauseSec")) == ("0", "00"))
    page.press("#workSec", "Enter")
    check("Einstellung: Enter startet", active(page) == "countdownScreen", active(page))
    tick(page, 8.5)
    skip(page)
    tick(page, 90.5)
    check("Ohne Pause: nach der Arbeit direkt fertig", active(page) == "doneScreen", active(page))
    h = history(page)
    check("Ohne Pause: Historie 90 s", h and h[-1]["s"] == 90, h)
    page.reload()
    check("Einstellung: bleibt nach Neustart gespeichert", text(page, "#sub-pareto") == "1 min 30 s Arbeit · ohne Pause", text(page, "#sub-pareto"))
    page.click("#mainScreen >> text=Historie")
    page.click("text=Verlauf löschen")
    page.click("#overlayYes")
    check("Verlauf löschen: Einträge weg", len(history(page)) == 0)
    page.click("#historyScreen .pause-btn")
    check("Verlauf löschen: Zeiten bleiben", text(page, "#sub-pareto") == "1 min 30 s Arbeit · ohne Pause", text(page, "#sub-pareto"))
    # Alte Daten aus Version 1.4 (ohne Zeiten) und kaputte Werte
    page.evaluate("localStorage.setItem('rt_history','{\"sessions\":[{\"t\":1,\"m\":\"lesen\",\"s\":60,\"c\":1}]}')")
    page.reload()
    check("Update von 1.4: Historie bleibt, Standardzeiten", len(history(page)) == 1 and text(page, "#sub-lesen") == "60 min Lesen · 5 min Pause", text(page, "#sub-lesen"))
    page.evaluate("localStorage.setItem('rt_history','{\"sessions\":[],\"times\":{\"lesen\":{\"w\":\"x\",\"p\":-5}}}')")
    page.reload()
    check("Kaputte Zeiten: Standardzeiten", text(page, "#sub-lesen") == "60 min Lesen · 5 min Pause", text(page, "#sub-lesen"))
    check("Einstellung: keine JS-Fehler", not err, err)

def browser_und_ton(browser):
    page, err = new_page(browser, android=False)
    check("Browser: Beenden-Knopf ausgeblendet", not page.is_visible(".exit-btn"))
    page.evaluate("window.__beeps=0;var __o=beep;beep=function(n){window.__beeps++;return __o(n);};0")
    start(page, "Training")
    skip(page)
    check("Browser: Ton ist nach dem Klick bereit", page.evaluate("audio !== null"))
    tick(page, 121)
    check("Browser: Ton beim Wechsel in die Pause", page.evaluate("window.__beeps") == 1, page.evaluate("window.__beeps"))
    tick(page, 181)
    check("Browser: Ton am Ende", page.evaluate("window.__beeps") == 2, page.evaluate("window.__beeps"))
    check("Browser: Historie in localStorage", len(history(page)) == 1)
    check("Browser: keine JS-Fehler", not err, err)
    page, err = new_page(browser)
    start(page, "Training")
    check("App: vibriert statt Ton", page.evaluate("audio === null"))
    # Spinne läuft nur vorwärts
    xs = page.evaluate("(function(){var a=[];for(var t=0;t<20;t+=0.05)a.push(spiderX(t));return a;})()")
    steps = [b - a for a, b in zip(xs, xs[1:])]
    check("Spinne: nie rückwärts, keine Sprünge > 15 px/Frame", all(0 <= x <= 15 for x in steps), (min(steps), max(steps)))

def info(browser):
    """Herausgeberangaben, und dass überall dieselbe Version steht."""
    page, err = new_page(browser)
    page.click(".copyright")
    check("Info: geht aus dem Menü auf", active(page) == "infoScreen", active(page))
    t = text(page, "#infoScreen")
    for wort in ("ColdFro Games", "Marvin Jaenich", "hello@coldfrogames.online", "Impressum", "Datenschutz", "GPL", "Gewährleistung", "Normen"):
        check(f"Info: nennt {wort}", wort in t)
    check("Info: Normen wird geladen", page.evaluate("[...document.querySelectorAll('.normen')].every(i=>i.naturalWidth===32)"))
    links = page.evaluate("[...document.querySelectorAll('#infoScreen a')].map(a=>[a.getAttribute('href'),a.target])")
    check("Info: Links öffnen außerhalb der App", links and all(z == "_blank" and h.startswith(("https://", "mailto:")) for h, z in links), links)
    check("Info: WebView2-Hinweis nur unter Windows", not page.is_visible("#thirdParty"))
    shot(page, "13_info")
    page.evaluate("window.onAndroidBack()")
    check("Info: Zurück führt ins Menü", active(page) == "mainScreen", active(page))
    check("Info: keine JS-Fehler", not err, err)
    root = pathlib.Path(__file__).resolve().parent.parent
    gefunden = {f: re.findall(muster, (root / f).read_text("utf-8")) for f, muster in {
        "assets/index.html": r"(?:v|Rhythm Timer |name=\"version\" content=\")(\d+\.\d+\.\d+)", "assets/sw.js": r"rhythm-([\d.]+)'",
        "AndroidManifest.xml": r'versionName="([\d.]+)"',
        "CHANGELOG.md": r"(?s)^.*?## ([\d.]+)"}.items()}
    check("Version ist überall gleich", len({v for vs in gefunden.values() for v in vs}) == 1 and all(gefunden.values()), gefunden)

OVL = """(function(a,b){var r=document.querySelector(a).getBoundingClientRect(),q=document.querySelector(b).getBoundingClientRect();
  return !(r.right<q.left||q.right<r.left||r.bottom<q.top||q.bottom<r.top);})"""
INSIDE = "(function(s){var r=document.querySelector(s).getBoundingClientRect();return r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight;})"

def layout(browser):
    for w, h in ((320, 568), (360, 640), (412, 915), (1280, 720)):
        page, err = new_page(browser, size=(w, h))
        n = f"{w}x{h}"
        check(f"{n}: Beenden-Knopf überdeckt Titel nicht", not page.evaluate(OVL + "('.title','.exit-btn')"))
        check(f"{n}: Copyright im Bild", page.is_visible("text=ColdFro Games") and page.evaluate(INSIDE + "('.copyright')"))
        shot(page, f"09_menu_{w}")
        page.click(".copyright")
        check(f"{n}: Beenden-Knopf überdeckt Info-Titel nicht", not page.evaluate(OVL + "('#infoScreen .history-head','.exit-btn')"))
        check(f"{n}: Info passt in die Breite, Menü-Knopf im Bild", page.evaluate("document.querySelector('.info-list').scrollWidth<=document.querySelector('.info-list').clientWidth")
              and page.evaluate(INSIDE + "('#infoScreen .pause-btn')"))
        shot(page, f"14_info_{w}")
        page.click("#infoScreen .pause-btn")
        page.click("#mainScreen >> text=Historie")
        check(f"{n}: Beenden-Knopf überdeckt Historie-Titel nicht", not page.evaluate(OVL + "('.history-head','.exit-btn')"))
        page.click("#historyScreen .pause-btn")
        page.click("#mainScreen >> text=Lesen")
        check(f"{n}: Beenden-Knopf überdeckt Zeiteinstellung nicht", not page.evaluate(OVL + "('.setup-head','.exit-btn')"))
        for sel in (".setup-card", "[aria-label='Pause länger']", "#pauseSec", "#setupGo"):
            check(f"{n}: Zeiteinstellung {sel} im Bild", page.evaluate(INSIDE + "(\"" + sel + "\")"))
        check(f"{n}: Plus-Knopf bleibt in der Karte", page.evaluate("document.querySelector('.time-pick .step-btn:last-child').getBoundingClientRect().right < document.querySelector('.setup-card').getBoundingClientRect().right - 8"))
        shot(page, f"10_zeit_{w}")
        set_time(page, "work", 240)
        page.click("#setupGo")
        tick(page, 8.5)
        if w == 412:
            tick(page, 8)
            shot(page, "11_warmup_spinne")
        skip(page)
        check(f"{n}: 240 min passen in die Anzeige", text(page, "#timeDisplay") in ("240:00", "239:59")
              and page.evaluate("document.querySelector('#timeDisplay').scrollWidth<=innerWidth"), text(page, "#timeDisplay"))
        shot(page, f"12_timer_{w}")
        check(f"{n}: keine JS-Fehler", not err, err)

GROUPS = [training_eigene_zeit, pareto, meditation, pause_stopp_sprung, zeiteinstellung, browser_und_ton, info, layout]

def run_group(name, html, shots):
    global HTML, SHOTS
    HTML, SHOTS = html, shots
    results.clear()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            globals()[name](browser)
            browser.close()
    except Exception as e:
        check(f"{name}: Gruppe abgebrochen", False, repr(e)[:400])
    return list(results)

if __name__ == "__main__":
    if not HTML:
        sys.exit(__doc__)
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(run_group, g.__name__, HTML, SHOTS) for g in GROUPS]
        alle = [r for j in jobs for r in j.result()]
    ok = sum(1 for r in alle if r[1])
    for name, passed, detail in alle:
        print(("OK   " if passed else "FAIL ") + name + ("" if passed else f"   -> {detail}"))
    print(f"\n{ok}/{len(alle)} bestanden")
    sys.exit(0 if ok == len(alle) else 1)
