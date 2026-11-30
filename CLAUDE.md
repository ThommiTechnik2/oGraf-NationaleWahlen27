# CLAUDE.md – Nationale Wahlen 2027

Grafik- und Produktionssystem für die SRF-Sendungen zu den Nationalen Wahlen 2027. Die Grafiken werden nach den
SRF-Referenzvideos von 2023 nachgebaut (`Referenz/`). Projektüberblick und Bedienung: `README.md`, offene Punkte:
`OFFENE_PUNKTE.md`.

## Über den Nutzer
- Thomas, Broadcast-Engineer und Regisseur (Grass Valley K-Frame/Kayenne, Stream Deck, Companion), noch relativ
  neu bei Programmieren, Git und GitHub.
- **Antworten auf Deutsch** (Schweizer Schreibweise: «ss» statt «ß»), einfach und ohne Fachjargon erklären.
  Bei Befehlen für das Terminal immer genau sagen, wo sie auszuführen sind.
- Nach Änderungen kurz sagen, was er auf welchem Rechner tun muss (Dateien holen, neu starten, Companion importieren).

## Rechner
- **Entwicklung:** die MacBooks des Nutzers (macOS). Start mit `Wahlen 2027 starten.command`.
- **Produktiv:** alle anderen Geräte, Linux (README Abschnitt H). Ein «oGraf-Rechner» mit Datenbanken,
  Grafik-Server und CasparCG für alle Sendungsarten; bedient wird vom Laptop aus (Browser, Stream Deck).
  Start mit `Wahlen 2027 starten.sh`, Stopp mit `Wahlen 2027 stoppen.sh`.
- Auf macOS entstehen beim Kopieren auf USB/Netz `._*`-Dateien (AppleDouble). Server und `verteilen.py` überspringen
  Dateien mit Punkt am Anfang; auf Linux löschen mit `find . -name '._*' -delete`.

## Aufbau
| Ordner/Datei | Inhalt |
|---|---|
| `Komponenten/<grafik>/` | OGraf-Pakete: `graphic.mjs`, `<name>.ograf.json`, `fonts/`, `thumbnails/1920x1080.png` |
| `Komponenten/_gemeinsam/` | Schriften (SRG SSR Type) und Kantonswappen, einmal zentral; `verteilen.py` kopiert sie in die Pakete |
| `Komponenten/_server/grafik_server.py` | Grafik-Server (Port 8795): OGraf-Server-API, Renderer über SSE, Controller, `/sd/...` für Companion, CasparCG-Wächter |
| `Komponenten/_server/*.html` | Menü, Renderer, Web-Controller, Recherche |
| `Komponenten/_server/companion/` | Companion-Export `Wahlen2027.companionconfig` (gzip-JSON) und Sicherungen |
| `Komponenten/_server/casparcg/` | `casparcg.config` und Anleitung für SDI an Kayenne und Videowand |
| `Komponenten/_server/test/` | End-to-End-Tests (Chrome über Playwright) |
| `Daten/Datenbank/` | SQLite (`wahlen_db.py`, `schema.sql`, `views.sql`), Daten-API `wahlen_api.py` (Port 8790), `grist_sync.py`, `historie_laden.py` |
| `Referenz/` | SRF-Referenzvideos und Unterlagen (u. a. `polis/`) |

## Feste Entscheide
- Alle Grafiken nach **EBU OGraf v1**: Web Component mit `load`, `dispose`, `playAction`, `stopAction`,
  `updateAction`, `customAction`. Manifest gegen das offizielle Schema prüfen.
  `actionDurations` in Millisekunden (nur beschreibend).
- Feste Bühne 1920×1080, skaliert auf jede 16:9-Grösse. Animationen mit WAAPI, danach `commitStyles()` und `cancel()`;
  Aktionen laufen über eine Warteschlange. Masse und Zeiten aus den Referenzvideos Bild für Bild messen.
- Farben SRF: Rot `#a80a18`, Hellgrau `#e0e0e0`, Text dunkel `#212121`.
- Ausgabe **1080i50** (EBU 1080i/25). Hauptausgang (Key/Fill an den Kayenne) und Videowand laufen über **CasparCG**
  mit **DeckLink Duo 2**. CasparCG spielt nur die Renderer-Seiten (`PLAY 1-10 [HTML] "<url>"`); gesteuert wird über den
  Grafik-Server. Kayenne-Key auf «Shaped» (Fill ist premultiplied).
- Stream Deck XL mit **Bitfocus Companion 5.x**, eigene Instanz nur für die Grafik. Tasten enthalten nur Pfade
  (`/sd/...`); die Adresse steht einmal in der Verbindung (Base URL).
- Daten aus **Grist** (selbst gehostet) über `grist_sync.py` nach SQLite. In den Grafiken erscheint nur, was in Grist
  «Freigegeben» hat.
- Bauchbinden und Programmhinweise teilen sich Layer 2.

## Sicherheitsregeln (immer einhalten)
- **Schlüssel nie in den Chat, nie in den Projektordner, nie ausgeben.** Grist: `~/.grist_api_key` (chmod 600) oder
  `GRIST_API_KEY`. Polis: `~/.polis_api_key` (chmod 600) oder `POLIS_AUTH_KEY`.
- **Polis-API** (`https://polisapi.media.int/v2`, intern bei SRG): nur lesen (GET). **Nie** `FlushETag`, `FlushData`,
  `FlushCache`, `EnableCache` oder `DisableCache` aufrufen – das sind Admin-Befehle, die alle Nutzer treffen.
- **TLS-Zertifikatsprüfung nie abschalten oder lockern** (auch nicht `VERIFY_X509_STRICT`). Bei Zertifikatsfehlern
  im Firmennetz: Schlüsselbund-Fallback in `historie_laden.py` oder ein anderes Netz.
- **Companion-Export des Nutzers** (`Wahlen2027.companionconfig`) nie ohne Sicherung ändern: vorher als
  `Wahlen2027_vor_<Thema>.companionconfig` sichern und immer auf seinem aktuellen Stand aufbauen.
- Nur löschen, was der Nutzer ausdrücklich nennt.
- Commit und Push nur, wenn der Nutzer es will.

## Arbeiten im Projekt
- Neue Grafik: Paket in `Komponenten/<name>/` nach dem Muster von `bauchbinde/`, dann `python3 Komponenten/_gemeinsam/verteilen.py`
  (kopiert Schriften und, falls `graphic.mjs` `./wappen/` nutzt, die Wappen). Controller im `grafik_server.py`
  nach dem Muster der bestehenden (`OgrafKlient`), Route unter `/sd/<kürzel>/...` und `/controller/api/<kürzel>/...`,
  Werte für Companion über `/sd/wert/<name>`, Kachel in `menu.html`, Seite in Companion, Doku in `Komponenten/README.md`.
- Neue Grist-Tabelle: in `grist_sync.py` (TABELLEN und `pull`), `schema.sql`, `views.sql`, Endpunkt in `wahlen_api.py`,
  `API.md` und `GRIST_SYNC.md` nachführen.
- Tests: `cd Komponenten/_server/test && python3 test_<name>.py <kopie-der-db.sqlite> 2023 <ausgabeordner>`.
  Tests, die in die Datenbank schreiben, nur mit einer **Kopie** laufen lassen. Grist-Abgleich:
  `bash Daten/Datenbank/test/test_sync.sh`.
- Nach einem Umbau prüfen: Manifest gültig, Test grün, Bilder mit der Referenz vergleichen.
