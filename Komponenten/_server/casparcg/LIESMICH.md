# CasparCG: SDI-Ausgabe an Kayenne und Videowand

CasparCG ist hier nur der «Browser mit SDI-Ausgang»: Sein HTML-Producer spielt die Renderer-Seiten des
Grafik-Servers ab und gibt sie über die DeckLink Duo 2 aus. Gesteuert wird alles wie bisher über
Stream Deck, Controller und Grafik-Server. An CasparCG geht nur ein einziger Befehl pro Kanal
(`PLAY 1-10 [HTML] http://127.0.0.1:8795/renderer?quelle=casparcg`), und den schickt der Grafik-Server selbst.

```
Laptop (Browser, Stream Deck/Companion) ──Netz──► oGraf-Rechner :8795  Grafik-Server
                                                        │
                        CasparCG Kanal 1 ◄──────────────┤ /renderer       ──► Duo 2 SDI 1 Fill + SDI 2 Key ──► Kayenne
                        CasparCG Kanal 2 ◄──────────────┘ /renderer/wand  ──► Duo 2 SDI 3 Fill             ──► Kayenne (Eingang) ──Aux──► Videowand / Sender
```

## Belegung der DeckLink Duo 2 (vier Einzelgeräte)

| Anschluss | CasparCG | Signal | Ziel |
|---|---|---|---|
| SDI 1 | Gerät 1 | Fill (Kanal 1) | Kayenne, Fill-Eingang |
| SDI 2 | Gerät 2 | Key (Kanal 1) | Kayenne, Key-Eingang |
| SDI 3 | Gerät 3 | Fill (Kanal 2) | Kayenne, weiterer Eingang |
| SDI 4 | – | frei (z. B. Rückweg/Eingang) | – |
| REF   | – | Studio-Referenz (Black Burst oder Tri-Level) | **unbedingt anschliessen** |

Kanal 1 gibt Fill und Key über zwei getrennte Geräte aus (`external_separate_device`). Ein Gerät darf in der
`casparcg.config` nur **einmal** vorkommen; deshalb liegt die Videowand-Grafik auf Gerät 3.

Die Videowand-Grafik (Kanal 2) geht damit nicht mehr direkt auf einen Projektor, sondern auf einen eigenen
Kayenne-Eingang. Von dort wird sie per **Aux** verteilt: auf die Videowand oder im Vollbild auf den Sender (PGM).
**Beim ersten Test prüfen**: eine Bauchbinde einblenden und auf beiden Leitungen nachsehen –
Key = weisse Fläche auf Schwarz, Fill = die farbige Grafik. Sind sie vertauscht, in der `casparcg.config`
bei Kanal 1 `device` und `key-device` tauschen. Die Nummerierung der Geräte folgt der Reihenfolge, die
Desktop Video meldet; beim ersten Start steht sie im CasparCG-Protokoll.

### Desktop Video Setup (einmalig)
1. Blackmagic **Desktop Video** installieren (Treiber, unter Linux das Paket von Blackmagic).
2. *Desktop Video Setup* öffnen → DeckLink Duo 2 → Profil mit **vier einzelnen Anschlüssen** wählen
   (jeder SDI-Anschluss ein eigenes Gerät, alle als Ausgang). Danach den Rechner neu starten.
3. Bei allen Geräten als Ausgang 1080i50 einstellen und den Referenzeingang aktivieren.


## Einstellungen am Kayenne

| Was | Einstellung | Warum |
|---|---|---|
| Format | 1080i50 (EBU 1080i/25) | muss dem CasparCG-Kanal entsprechen (`1080i5000`) |
| Key-Typ | Linear Key mit separatem Key-Signal (Key/Fill-Paar) | |
| **Shaped / Unshaped** | **Shaped** (Fill ist bereits mit Alpha verrechnet, «premultiplied») | sonst dunkle oder helle Säume an halbdurchsichtigen Kanten, besonders beim Ein-/Ausblenden |
| Clip / Gain | Standard (kein Zusatz-Clip) | sonst werden weiche Kanten hart |
| Timing | Eingänge im Referenztakt; CasparCG verzögert um wenige Frames | für Grafiken unkritisch |

Prüfen mit einer Grafik, die weich ein- und ausblendet (z. B. Bauchbinde): Saum dunkel → auf «Shaped»
stellen; Grafik zu durchsichtig/blass → «Unshaped» war richtig. Der Begriff heisst je nach Software-Stand
auch «Premultiplied»/«Additive».

## CasparCG installieren (Linux Mint)
- CasparCG Server von https://github.com/CasparCG/server/releases (Ubuntu-Paket passend zu Mint 22 = Ubuntu 24.04).
- Das Startskript `Wahlen 2027 starten.sh` findet CasparCG selbst, startet es mit dieser `casparcg.config`
  (Arbeitsordner `~/.local/state/Wahlen2027/casparcg/`) und hält es am Laufen. Der Grafik-Server verbindet sich
  dann von selbst; im Menü erscheint die Lampe **CasparCG (SDI)**.

## Wenn etwas hängt
- Menü → **CasparCG (SDI) › neu laden** oder Stream-Deck-Taste mit `http://<rechner>:8795/sd/caspar/neu`:
  lädt die Renderer-Seiten in CasparCG neu. Was auf Sendung war, erscheint danach wieder.
- Stürzt CasparCG ab, startet das Startskript es neu, und der Grafik-Server lädt die Seiten automatisch.
- Protokolle: `~/.local/state/Wahlen2027/casparcg.log` und `grafik.log`.
