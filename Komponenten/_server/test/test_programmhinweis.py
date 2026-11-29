#!/usr/bin/env python3
"""End-to-End-Test Programmhinweise: Wahlen-API + Grafik-Server + Renderer (Chrome), Steuerung über /sd/ph/...

    python3 test_programmhinweis.py <db.sqlite> <jahr> <ausgabeordner> [wahlen_db-ordner]

Achtung: schreibt Test-Programmhinweise in die Tabelle «programmhinweis» der angegebenen Datenbank
(nur mit einer Kopie laufen lassen).
"""
import json, os, sqlite3, subprocess, sys, time, urllib.request, urllib.error
from playwright.sync_api import sync_playwright

HIER = os.path.dirname(os.path.abspath(__file__))
DB, JAHR, AUS = sys.argv[1], sys.argv[2], sys.argv[3]
DB_ORDNER = sys.argv[4] if len(sys.argv) > 4 else os.path.join(HIER, "..", "..", "..", "Daten", "Datenbank")
os.makedirs(AUS, exist_ok=True)
fehler = []

def pruefe(name, ist, soll):
    ok = ist == soll
    print(f"  {'OK  ' if ok else 'FEHL'} {name}: {ist!r}" + ("" if ok else f"  (erwartet {soll!r})"))
    if not ok:
        fehler.append(name)

def sd(befehl, erwarte=200, kuerzel="ph", **body):
    url = f"http://127.0.0.1:8795/sd/{kuerzel}/{befehl}"
    req = urllib.request.Request(url, method="POST" if body else "GET",
                                 data=json.dumps(body).encode() if body else None, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code, d = r.status, (json.loads(r.read()) if "json" in r.headers.get("Content-Type", "") else r.read().decode())
    except urllib.error.HTTPError as e:
        code, d = e.code, json.loads(e.read())
    if code != erwarte:
        fehler.append(f"{befehl}: {code}")
        print(f"  FEHL {befehl}: HTTP {code} {d}")
    return d

def wert(name):
    with urllib.request.urlopen(f"http://127.0.0.1:8795/sd/wert/{name}") as r:
        return r.read().decode()

def warten(url):
    for _ in range(50):
        try:
            urllib.request.urlopen(url, timeout=1); return
        except Exception:
            time.sleep(0.2)
    raise SystemExit(f"{url} startet nicht")

# Testdaten
subprocess.run([sys.executable, os.path.join(DB_ORDNER, "wahlen_db.py"), "views", DB], check=True, stdout=subprocess.DEVNULL)
db = sqlite3.connect(DB)
db.execute("DELETE FROM programmhinweis")
db.executemany("INSERT INTO programmhinweis VALUES (?,?,?,?,?,?)", [
    (1, "16:00", "Erste Nationale Hochrechnung", "de", 2, 1),
    (2, "13:20", "Erste Stimmen aus dem Bundeshaus", "de", 1, 1),
    (3, "18:00", "Elefantenrunde", "de", 3, 1),
    (4, "20:00", "Nicht freigegeben", "de", 4, 0)])
db.commit(); db.close()

api = subprocess.Popen([sys.executable, os.path.join(DB_ORDNER, "wahlen_api.py"), "--db", DB, "--jahr", JAHR],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
srv = subprocess.Popen([sys.executable, os.path.join(HIER, "..", "grafik_server.py"), "--jahr", JAHR],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    warten("http://127.0.0.1:8790/api")
    warten("http://127.0.0.1:8795/ograf/v1/")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--force-color-profile=srgb"])
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        konsole = []
        page.on("pageerror", lambda e: konsole.append(f"pageerror: {e}"))
        page.goto("http://127.0.0.1:8795/renderer?hintergrund=%23345")
        time.sleep(0.5)
        bild = lambda n: page.screenshot(path=os.path.join(AUS, f"{n}.png"))
        sichtbar = lambda: page.evaluate("""(() => { const host = [...document.querySelectorAll('*')].find(e => e.shadowRoot && e.shadowRoot.querySelector('.zeile'));
            if (!host) return null;
            return [...host.shadowRoot.querySelectorAll('.zeile')].map(z => getComputedStyle(z).visibility === 'visible' && getComputedStyle(z).opacity === '1') })()""")

        print("== oGraf-Server-API und Liste")
        with urllib.request.urlopen("http://127.0.0.1:8795/ograf/v1/graphics") as r:
            ids = [g["id"] for g in json.loads(r.read())["graphics"]]
        pruefe("Grafik gelistet", "wahlen2027-programmhinweis" in ids, True)
        z = sd("zustand")
        pruefe("Liste nach Reihenfolge, nur freigegeben", [e["zeit"] for e in z["liste"]], ["13:20", "16:00", "18:00"])
        pruefe("Auto: die ersten 2", [e["titel"] for e in z["zeilen"]], ["Erste Stimmen aus dem Bundeshaus", "Erste Nationale Hochrechnung"])
        pruefe("Anzeige bereit", wert("ph_anzeige"), "BEREIT\n2 Zeilen")

        print("== Schrittweise: Ein, Weiter, Weiter = Aus")
        z = sd("ein"); time.sleep(0.8); bild("01_zeile1")
        pruefe("Ein", (z["auf_sendung"], z["sichtbar"]), (True, 1))
        pruefe("Renderer Zeilen", sichtbar(), [True, False, False])
        pruefe("Anzeige", wert("ph_anzeige"), "ON AIR\n1 / 2")
        z = sd("weiter"); time.sleep(0.8); bild("02_zeile2")
        pruefe("Weiter", (z["auf_sendung"], z["sichtbar"]), (True, 2))
        pruefe("Renderer Zeilen", sichtbar(), [True, True, False])
        z = sd("weiter"); time.sleep(0.5)
        pruefe("Weiter nach letzter = aus", z["auf_sendung"], False)
        pruefe("Renderer leer", sichtbar(), [False, False, False])

        print("== Auf Sendung ändern")
        sd("ein"); sd("weiter"); time.sleep(0.8)
        z = sd("auto/3"); time.sleep(0.8)
        pruefe("Dritte Zeile ausgewählt, noch nicht sichtbar", (len(z["zeilen"]), z["sichtbar"]), (3, 2))
        z = sd("weiter"); time.sleep(0.8); bild("03_drei_zeilen")
        pruefe("Dritte Zeile", sichtbar(), [True, True, True])
        z = sd("zeilen", zeilen=[{"zeit": "13:20", "titel": "Erste Stimmen aus dem Bundeshaus"},
                                 {"zeit": "17:30", "titel": "Von Hand geändert"}]); time.sleep(1.0); bild("04_von_hand")
        pruefe("Von Hand", (z["auto"], [e["titel"] for e in z["zeilen"]]), (False, ["Erste Stimmen aus dem Bundeshaus", "Von Hand geändert"]))
        pruefe("Renderer Zeilen", sichtbar(), [True, True, False])
        txt = page.evaluate("""(() => { const h = [...document.querySelectorAll('*')].find(e => e.shadowRoot && e.shadowRoot.querySelector('.zeile'));
            return [...h.shadowRoot.querySelectorAll('.titel .txt')].map(e => e.textContent) })()""")
        pruefe("Text in der Grafik", txt[:2], ["Erste Stimmen aus dem Bundeshaus", "Von Hand geändert"])

        print("== Alle auf einmal")
        sd("aus"); time.sleep(0.4)
        z = sd("schrittweise/aus")
        pruefe("Schrittweise aus", z["schrittweise"], False)
        z = sd("ein"); time.sleep(0.9); bild("05_alle")
        pruefe("Alle Zeilen", (z["sichtbar"], sichtbar()), (2, [True, True, False]))
        sd("schrittweise/an")

        print("== Bauchbinde nimmt den Platz")
        try:
            urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8795/sd/bb/frei?zeile1=Test&ein=1"), timeout=30)
        except urllib.error.HTTPError as e:
            print("  Bauchbinde:", e.code)
        time.sleep(0.8)
        pruefe("Programmhinweis aus, wenn Bauchbinde kommt", sd("zustand")["auf_sendung"], False)
        z = sd("ein"); time.sleep(0.8)
        with urllib.request.urlopen("http://127.0.0.1:8795/sd/bb/zustand") as r:
            pruefe("Bauchbinde aus, wenn Programmhinweis kommt", json.loads(r.read())["auf_sendung"], False)

        print("== Neu laden des Renderers stellt wieder her")
        sd("weiter"); time.sleep(0.6)
        page.reload(); time.sleep(1.5)
        pruefe("Wiederhergestellt", sichtbar(), [True, True, False])

        print("== Fehlerfälle")
        sd("aus"); sd("zeilen", zeilen=[])
        sd("ein", erwarte=409)
        sd("gibtsnicht", erwarte=404)
        sd("dazu/999", erwarte=404)
        z = sd("dazu/3")
        pruefe("Dazu aus Grist", [e["titel"] for e in z["zeilen"]], ["Elefantenrunde"])
        pruefe("Menü-Zustand", "programmhinweis" in json.loads(urllib.request.urlopen("http://127.0.0.1:8795/controller/api/system").read())["auf_sendung"], True)
        with urllib.request.urlopen("http://127.0.0.1:8795/controller/programmhinweise") as r:
            pruefe("Controller-Seite", r.status, 200)
        cp = browser.new_page(viewport={"width": 1500, "height": 900})
        cp.on("pageerror", lambda e: konsole.append(f"controller: {e}"))
        cp.goto("http://127.0.0.1:8795/controller/programmhinweise"); time.sleep(1.5)
        cp.screenshot(path=os.path.join(AUS, "06_controller.png"))
        pruefe("Konsolenfehler", konsole, [])
        browser.close()
finally:
    srv.terminate(); api.terminate()
    srv.wait(); api.wait()

print("\nALLES OK" if not fehler else f"\nFEHLER: {fehler}")
sys.exit(1 if fehler else 0)
