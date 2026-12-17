"""Automatischer Funktionstest für Rhythm Timer (headless Chrome, vorgespulte Uhr).
Copyright (C) 2026 ColdFro Games · SPDX-License-Identifier: GPL-3.0-or-later
Aufruf: python3 tests/run_tests.py assets/index.html [screenshot-ordner]
"""
import sys, json, pathlib
from playwright.sync_api import sync_playwright

HTML = pathlib.Path(sys.argv[1]).resolve().as_uri()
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

def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))

def new_page(browser, android=True):
    ctx = browser.new_context(viewport={"width": 412, "height": 915}, device_scale_factor=1)
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.clock.install(time=1_766_000_000_000)
    if android:
        page.add_init_script(ANDROID_MOCK)
    else:
        page.add_init_script("window.__log={vib:[],exit:0}; navigator.vibrate=function(p){window.__log.vib.push('web:'+JSON.stringify(p));return true;};")
    page.goto(HTML)
    return page, errors

def tick(page, seconds, step=0.2):
    """Uhr in kleinen Schritten vorspulen, damit Intervalle normal feuern."""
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

with sync_playwright() as p:
    browser = p.chromium.launch()

    # --- 1. Meditation komplett ---
    page, err = new_page(browser)
    shot(page, "01_menu")
    page.click("text=Meditation")
    check("Meditation: Countdown startet", active(page) == "countdownScreen")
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
    check("Meditation: Historie 1 Eintrag abgeschlossen", len(h) == 1 and h[0]["c"] == 1, h)
    check("Meditation: Historie-Dauer = 420 s", h and h[0]["s"] == 420, h[0]["s"] if h else None)
    vib = page.evaluate("window.__log.vib")
    check("Meditation: Alarm vibriert", any("500" in v for v in vib), vib)
    shot(page, "03_geschafft")
    check("Meditation: keine JS-Fehler", not err, err)

    # --- 2. Pareto mit Warmup, Arbeit und Pause ---
    page, err = new_page(browser)
    page.click("text=Pareto")
    tick(page, 8.5)
    check("Pareto: Warmup läuft", active(page) == "warmupScreen", active(page))
    tick(page, 5)
    shot(page, "04_warmup_texte")
    tick(page, 16)
    check("Pareto: nach 20 s Warmup Timer", active(page) == "timerScreen", active(page))
    tick(page, 10 * 60)
    check("Pareto: nach 10 min ca. 10:00 übrig", text(page, "#timeDisplay") in ("10:00", "09:59", "10:01"), text(page, "#timeDisplay"))
    tick(page, 10 * 60 + 1)
    check("Pareto: Pause-Phase", text(page, "#statusText") == "Pause", text(page, "#statusText"))
    check("Pareto: Vibration beim Wechsel", len(page.evaluate("window.__log.vib")) >= 1)
    shot(page, "05_pause")
    tick(page, 3 * 60 + 1)
    check("Pareto: fertig nach Pause", active(page) == "doneScreen", active(page))
    h = history(page)
    check("Pareto: Historie-Dauer = 1380 s", h and h[-1]["s"] == 1380, h[-1]["s"] if h else None)
    page.click("text=Weiter")
    check("Pareto: Weiter startet nächsten Durchgang", active(page) == "timerScreen")
    check("Pareto: Durchgangszähler steht bei 1", "1" in text(page, "#cyclesDisplay"), text(page, "#cyclesDisplay"))
    check("Pareto: keine JS-Fehler", not err, err)

    # --- 3. Pause / Weiter ---
    page, err = new_page(browser)
    page.click("text=Training")
    tick(page, 8.5)
    page.click("text=Überspringen")
    check("Training: Überspringen startet Timer", active(page) == "timerScreen")
    tick(page, 30)
    before = text(page, "#timeDisplay")
    page.click("#pauseBtn")
    tick(page, 90)
    after = text(page, "#timeDisplay")
    check("Pause: Zeit steht still", before == after, f"{before} -> {after}")
    page.click("#pauseBtn")
    tick(page, 10)
    check("Pause: läuft danach weiter", text(page, "#timeDisplay") in ("01:21", "01:20", "01:19"), text(page, "#timeDisplay"))

    # --- 4. Stopp = Abbruch in Historie ---
    page.click("text=Stopp")
    page.click("#overlayYes")
    check("Stopp: zurück im Menü", active(page) == "mainScreen")
    h = history(page)
    check("Stopp: als Abbruch gespeichert, 40 s", h and h[-1]["c"] == 0 and h[-1]["s"] == 40, h)
    page.click("text=Historie")
    check("Historie: Abbruch angezeigt", text(page, "#histAborted") == "1", text(page, "#histAborted"))
    shot(page, "06_historie")
    check("Stopp/Historie: keine JS-Fehler", not err, err)

    # --- 5. Gesperrtes Handy: Uhr springt 4 min auf einmal ---
    page, err = new_page(browser)
    page.click("text=Training")
    tick(page, 8.5)
    page.click("text=Überspringen")
    page.clock.fast_forward(4 * 60 * 1000)   # Timer feuern nur einmal, wie nach dem Entsperren
    tick(page, 0.5)
    check("Sprung 4 min: in Pause mit ca. 1:00 Rest", text(page, "#statusText") == "Pause"
          and text(page, "#timeDisplay") in ("01:00", "00:59"), f"{text(page, '#statusText')} {text(page, '#timeDisplay')}")
    page.clock.fast_forward(10 * 60 * 1000)
    tick(page, 0.5)
    check("Sprung 10 min: Durchgang fertig", active(page) == "doneScreen", active(page))
    h = history(page)
    check("Sprung: Historie-Dauer = 300 s", h and h[-1]["s"] == 300, h[-1]["s"] if h else None)

    # --- 6. Zurück-Taste und Beenden ---
    page, err = new_page(browser)
    page.evaluate("window.onAndroidBack()")
    check("Zurück im Menü fragt nach Beenden", page.is_visible("#overlay"))
    page.click("#overlayYes")
    check("Beenden ruft Android.exitApp", page.evaluate("window.__log.exit") == 1)

    # --- 7. Spinne bewegt sich nur vorwärts ---
    page, err = new_page(browser)
    has = page.evaluate("typeof spiderX === 'function'")
    if has:
        xs = page.evaluate("(function(){var a=[];for(var t=0;t<20;t+=0.05)a.push(spiderX(t));return a;})()")
        steps = [b - a for a, b in zip(xs, xs[1:])]
        check("Spinne: nie rückwärts, keine Sprünge > 15 px/Frame", all(0 <= s <= 15 for s in steps), (min(steps), max(steps)))
    else:
        # alte Formel nachrechnen
        import math
        xs = [t * (100 + math.sin(t * 0.7) * 80) for t in [i * 0.05 for i in range(400)]]
        steps = [b - a for a, b in zip(xs, xs[1:])]
        check("Spinne: nie rückwärts, keine Sprünge > 15 px/Frame", all(0 <= s <= 15 for s in steps), (round(min(steps), 1), round(max(steps), 1)))
    page.click("text=Lesen")
    tick(page, 12)
    shot(page, "07_warmup_spinne")

    # --- 8. Browser ohne Android-Brücke ---
    page, err = new_page(browser, android=False)
    check("Browser: Beenden-Knopf ausgeblendet", not page.is_visible(".exit-btn"))
    page.click("text=Meditation")
    tick(page, 8.5 + 421)
    check("Browser: Historie in localStorage", len(history(page)) == 1)
    check("Browser: keine JS-Fehler", not err, err)

    # --- 9. Copyright ---
    page, err = new_page(browser)
    check("Copyright im Menü sichtbar", page.is_visible("text=ColdFro Games"))
    page.set_viewport_size({"width": 360, "height": 640})
    shot(page, "08_menu_klein")
    box = page.evaluate("(function(){var r=document.querySelector('.copyright').getBoundingClientRect();return r.bottom<=innerHeight;})()") if page.query_selector(".copyright") else False
    check("Copyright auch auf kleinem Display im Bild (360x640)", box)

    # --- 10. Nichts überdeckt sich ---
    OVL = """(function(a,b){var r=document.querySelector(a).getBoundingClientRect(),q=document.querySelector(b).getBoundingClientRect();
      return !(r.right<q.left||q.right<r.left||r.bottom<q.top||q.bottom<r.top);})"""
    for w, h in ((360, 640), (412, 915)):
        page, err = new_page(browser)
        page.set_viewport_size({"width": w, "height": h})
        check(f"{w}x{h}: Beenden-Knopf überdeckt Titel nicht", not page.evaluate(OVL + "('.title','.exit-btn')"))
        check(f"{w}x{h}: Copyright im Bild", page.evaluate("document.querySelector('.copyright').getBoundingClientRect().bottom<=innerHeight"))
        page.click("text=Historie")
        check(f"{w}x{h}: Beenden-Knopf überdeckt Historie-Titel nicht", not page.evaluate(OVL + "('.history-head','.exit-btn')"))
        shot(page, f"09_historie_{w}")
        page.click("#historyScreen .pause-btn")
        shot(page, f"10_menu_{w}")

    browser.close()

ok = sum(1 for r in results if r[1])
for name, passed, detail in results:
    print(("OK   " if passed else "FAIL ") + name + ("" if passed else f"   -> {detail}"))
print(f"\n{ok}/{len(results)} bestanden")
