# Grafik-Engine Studio Bundeshaus – oGraf auf eigener Hardware

Stand: 02.12.2026 · Entwurf zur Abstimmung mit Technik, Redaktion, Design und IT

## Worum es geht

Ein vorhandener Tower-PC wird neu mit **AlmaLinux** aufgesetzt und zur **Grafik-Engine des Studios
Bundeshaus**. Nicht für eine Sendung, sondern als feste Einrichtung für die Sendungen aus Bern:
**Rundschau Talk**, **ecoTalk**, die **Wahlen** – und absehbar weitere.

Die Grafik im Studio macht heute **Ross CG**. Im PoC **fährt die Engine die Grafik**, Ross bleibt
als Rückfall bereit – zweitrangig, nicht parallel gleichberechtigt (Punkt 2.4). Über eine Ablösung
ist damit nichts entschieden: diese Frage stellt sich erst nach dem PoC, und sie wäre dann eine
wirtschaftliche, keine technische.

**Es ist keine Idee auf dem Papier mehr.** Am Sonntag, 29. November 2026, lief die Anlage parallel
mit. Die Entscheider haben sie gesehen, für gut befunden, und es liegen bereits Wünsche für die
Wahlgrafiken vor. Dieses Papier beschreibt deshalb nicht, ob man es versuchen sollte, sondern
unter welchen Bedingungen aus dem gelungenen Parallellauf eine Einrichtung wird, die trägt.

Die Grafiken sind **oGraf-Komponenten**: HTML-Grafiken, die in einem Browser laufen und über
CasparCG als Key/Fill auf SDI gehen. Keine proprietäre Template-Engine, keine Lizenz pro Platz,
und eine neue Grafikform entsteht in HTML statt in einem Template-Editor. Das ist der Grund,
warum sich der Versuch lohnt.

**Bern ist der Proof of Concept.** Funktioniert die Engine hier über eine längere Zeit im echten
Sendebetrieb, lässt sich dasselbe Paket auf weitere Studios übertragen. Deshalb ist bei jeder
Entscheidung in diesem Papier mitzudenken: *Geht das auch im nächsten Studio, oder ist es eine
Berner Einzellösung?*

Die **Wahlen 2027** sind in diesem Bild nicht der Zweck, sondern der härteste Lastfall (Punkt 2.1).
Die bestehende Wahl-Anlage ist in [README.md](README.md) (Abschnitt H) und
[Komponenten/README.md](Komponenten/README.md) beschrieben.

---

## 1. Der ehrliche Teil zuerst: was noch nicht Engine ist

Die Hardware und das Betriebssystem sind der einfache Teil dieses Projekts. Der eigentliche
Aufwand liegt woanders, und das sollte vor dem ersten Antrag auf dem Tisch liegen:

**Die heutige Anlage ist auf die Wahlen zugeschnitten, nicht auf einen Sendebetrieb.** Der
Grafik-Server startet mit `--jahr 2027`, die Controller heissen `controller/kanton` und
`controller/schweiz`, die Datenbank ist eine Wahldatenbank, die Startskripte heissen
`Wahlen 2027 starten.sh`. Das ist für seinen Zweck gut gebaut – aber es ist eine Sendungslösung,
die zufällig auf eigener Hardware läuft.

Für eine Engine braucht es eine Trennung in zwei Schichten:

| Schicht | Inhalt | Ändert sich |
|---|---|---|
| **Engine** | Grafik-Server, Renderer, CasparCG-Anbindung, Companion, oGraf-API, Statusanzeige | selten, gleich in jedem Studio |
| **Sendungspaket** | die oGraf-Komponenten einer Sendung, ihre Datenquelle, ihre Companion-Seiten | pro Sendung |

Konkret heisst das drei Pakete auf einer Engine – `rundschau-talk`, `ecotalk`, `wahlen-2027` – und
nicht drei Anlagen. Das «evtl. noch so manches Andere» ist genau der Grund, warum diese Trennung
nicht aufgeschoben werden sollte: jedes weitere Paket ist danach billig, ohne die Trennung ist
jedes weitere Paket ein neues Projekt.

Erst dann lässt sich sagen «wir legen die Sendung X auf die Engine» statt «wir bauen eine neue
Anlage». Und erst dann ist der Schritt ins nächste Studio ein Installationsvorgang und nicht ein
zweites Projekt.

**Das ist Entwicklungsarbeit, kein Einrichtungsschritt.** Sie lässt sich etappiert machen (Punkt 11)
und muss für den PoC nicht fertig sein – aber sie muss eingeplant und benannt sein. Wird dieser
Punkt übersprungen, entsteht in Bern eine Einzellösung, und der PoC beweist dann nichts über
das nächste Studio.

---

## 2. Was die Engine leisten muss

### 2.1 Die Sendungen

| Sendung | Was die Engine übernimmt | Heute |
|---|---|---|
| **Rundschau Talk** | Bauchbinden, Programmhinweise, Zitat- und Aussagen-Inserts | Ross CG |
| **ecoTalk** | dasselbe; dazu Zahlengrafiken, wenn eine Sendung sie braucht | Ross CG |
| **Wahlen 2027** | kompletter datengetriebener Satz: Inserts Kanton/Schweiz, Videowand National, Recherche | neu, gibt es so noch nicht |
| **weitere** | offen – «evtl. noch so manches Andere» | – |

Die beiden Talks sind der Alltagsfall: regelmässig und mit überschaubarem Risiko, weil Ross für
dieselben Grafiken als Rückfall bereitsteht. Das tägliche Geschäft dort sind Bauchbinden,
Programmhinweise und Inserts.

**Zahlengrafiken** sind heute in den Talks kein fester Bestandteil – aber ein absehbarer Bedarf:
für die Wahlen liegen seit dem Parallellauf bereits Wünsche vor, und für einzelne Sendungen wird
das ebenfalls kommen. Genau dort liegt die Stärke der Engine (Punkt 2.4), weshalb sie als
Möglichkeit mitgeplant, aber nicht als bestehende Anforderung behauptet wird.

Die Wahlen sind der **härteste Lastfall**: Dauerbetrieb über eine ganze Nacht, Daten von aussen,
Videowand, viele Grafiken unter Zeitdruck. Was dort hält, hält im Alltag.

### 2.2 Was für jede Sendung gilt

| Aufgabe | Bemerkung |
|---|---|
| Inserts und Zitate einblenden | sendungsabhängig, das Hauptgeschäft in den Talks |
| Zahlen- und Datengrafiken | nach Bedarf, aus Grist bzw. der Datenbank – nicht von Hand getippt |
| Bauchbinden | Komponente vorhanden und erprobt: Grist-Liste, Freitext, Auto-Aus, Gästerunden-Bedienung |
| Programmhinweise | bestehende Komponente `Komponenten/programmhinweis/` |
| Key/Fill als SDI an den Kayenne | CasparCG Kanal 1, 1080i50, **Shaped** |
| Vollbild-/Videowandgrafik | CasparCG Kanal 2 → Kayenne-Eingang → **Aux** (Videowand oder PGM) |
| Bedienung annehmen | Companion auf diesem Rechner; Stream Deck XL und Web-Controller am angehängten Notebook |
| Nach dem Einschalten von selbst betriebsbereit sein | ohne Terminalfenster, ohne Handgriffe – siehe Punkt 9 |

### 2.3 Zusätzlich an Wahl- und Abstimmungssonntagen

| Aufgabe | Bemerkung |
|---|---|
| **Werte aus Polis (SRF) holen** | Stand 01.12.2026 die Hauptquelle für die Wahlsendung – Punkt 12.2 |
| Resultate vom BFS holen | ab Sonntag 12:00, alle paar Minuten, über Internet (Punkt 12.1) |
| **Handeingabe durch den Operator** | er fragt mehrere Quellen ab und tippt Werte ein, **bevor** sie in der Datenbank stehen – siehe unten |
| Daten der Redaktion aus Grist übernehmen | Bauchbinden, Programmhinweise, redaktionelle Angaben |
| Datengetriebene Grafiken rechnen und zeigen | Inserts Kanton/Schweiz, Videowand National |
| Recherche-Seite für die Moderation | Historie seit 1848 bzw. 1971 |
| iPad am Moderationstisch (`/moderator`) | Moderator fährt Hochrechnung National, Schweiz und Wahlbeteiligung selbst ab – nur EIN/WEITER/ZURÜCK/AUS |
| Über Stunden durchhalten | Start am Vormittag, kein geplanter Neustart |

#### Handeingabe durch den Operator (Entscheid vom 01.12.2026)

Die Werte für die Wahlsendung kommen aus **Polis**. Zusätzlich fragt der Operator mehrere Quellen
ab und kann Zahlen **von Hand eingeben, bevor** der Datenbankeintrag da ist – damit die Grafik
nicht auf den automatischen Abgleich warten muss. Das ist neu: heute pflegt die Redaktion Grist,
und der Rest kommt automatisch.

Als Nebeneffekt löst das ein Problem: **die Handeingabe ist zugleich der Rückfall, wenn Polis
ausfällt.** Fällt die Verbindung ins Media-Netz weg, sendet die Anlage trotzdem.

Vier Punkte, die vor dem Bauen zu entscheiden sind – der erste ist der wichtigste:

- [ ] **Vorrang-Regel.** Was passiert, wenn der Operator 29.0 eintippt und zwei Minuten später
      der Abgleich einen anderen Wert liefert? Vorschlag: **der Handwert gewinnt und bleibt
      stehen**, bis ihn jemand ausdrücklich freigibt oder zurücksetzt. Ein automatischer Wert, der
      den Handwert stillschweigend überschreibt, ist der sicherste Weg zu einer falschen Zahl auf
      Sendung – und niemand merkt, woher sie kam.
- [ ] **Sichtbar machen, was gilt.** In der Bedienoberfläche muss zu jedem Wert stehen, woher er
      kommt (Polis, BFS, von Hand) und wie alt er ist. Die Quelle gehört mitgeführt, nicht nur die
      Zahl.
- [ ] **Tippfehler gehen direkt ins Bild.** Eine Plausibilitätsprüfung vor dem Einblenden:
      Summe der Parteistärken ungefähr 100 %, auffällige Abweichung zum Vorwert, leere Pflichtfelder.
      Lieber eine Warnung zu viel als eine 92.0 statt 29.0 auf der Videowand.
- [ ] **Wer darf eingeben?** Redaktion über Grist und Operator über die Schnelleingabe schreiben
      sonst auf dieselben Werte. Zuständigkeit pro Wert festlegen, sonst überschreiben sich zwei
      Leute gegenseitig.

Das ist **Entwicklungsarbeit am Wahl-Sendungspaket**, nicht nur eine Netzfreigabe: es braucht eine
Eingabemaske, die Vorrang-Logik und die Anzeige der Quelle. Einplanen, bevor die Wahlnacht naht.

### 2.4 Verhältnis zu Ross CG

**Im PoC fährt die Engine, Ross ist Rückfall – zweitrangig, nicht gleichberechtigt.** Die Sendung
läuft also auf oGraf; Ross steht bereit, falls etwas klemmt. Das ist eine bewusste Entscheidung und
der Grund, warum die Betriebspunkte in Punkt 9 kein Beiwerk sind.

| | Ross CG | oGraf-Engine |
|---|---|---|
| Bauchbinden im Routinebetrieb | bewährt, Operator kennen es; Daten von Hand ins Template | Komponente erprobt; Liste kommt aus Grist, ohne Abtippen |
| Neue Grafikform kurzfristig | Template bauen, dauert und braucht Ross-Kenntnisse | HTML und CSS, von mehr Leuten beherrschbar |
| Viele Grafiken aus einer Datenquelle | pro Grafik Handarbeit, skaliert schlecht | Kerngeschäft: eine Komponente, beliebig viele Datensätze |
| Daten von aussen (BFS, Tabellen, API) | aufwendig anzubinden | direkt, ist eingebaut |
| Support bei Störung | Hersteller, Wartungsvertrag | wir selbst – offener Punkt, siehe Punkt 9 |
| Kosten pro weiterem Platz | Lizenz | keine |

### Womit anfangen

Mit den **Bauchbinden**, und zwar aus drei Gründen:

1. **Die Komponente ist fertig und erprobt** – Grist-Liste mit Freigabe-Filter, Freitext für
   Spontanes, Auto-Aus in Stufen, Tastaturbedienung für Gästerunden
   (`Komponenten/bauchbinde/`, Beschreibung in `Komponenten/README.md`).
2. **Der Rückfall ist der bestmögliche:** Ross kann genau diese Grafik auch. Bei einer Grafik, die
   es nur auf der Engine gibt, fehlt sie im Störungsfall ersatzlos.
3. **Bauchbinden kommen oft vor.** Betriebserfahrung sammelt man mit Masse, nicht mit
   Spezialitäten – und Betriebsstabilität ist das Kriterium, an dem der PoC am ehesten scheitert.

Der Gewinn gegenüber Ross liegt dabei nicht in der Darstellung, sondern im **Weg der Daten**: die
Redaktion pflegt die Gäste in Grist, die Binde entsteht ohne Abtippen. Zahlengrafiken kommen
danach, sobald eine Sendung sie braucht – dort ist der Abstand zu Ross am grössten, aber es gibt
keinen Rückfall, also gehören sie nicht an den Anfang.

### Zu klären, bevor die erste Sendung läuft

- [ ] **Keyer und Eingänge am Kayenne:** Ross belegt bereits Keyer. Welcher Keyer und welche
      Eingänge bekommt die Engine? Festlegen und dokumentieren.
- [ ] **Ross als Rückfall muss echt sein.** Ein Backup, das im Störungsfall erst befüllt werden
      müsste, ist keines: die Gästedaten müssen auch dort bereitstehen, und die Umschaltung muss
      geübt sein. Sonst steht «Ross übernimmt» nur auf dem Papier.
- [ ] **Design-Abgleich vor der ersten Sendung.** Die Grafiken werden gegen die Ross-Ausgabe
      geprüft, bis kein sichtbarer Unterschied bleibt; marginale Abweichungen sind in Ordnung.
      Wichtig ist der Umschaltfall: Wechselt eine Sendung auf Ross, soll das nicht auffallen.
- [ ] **Logos als Vektorgrafik** (SVG) einbauen, nicht als Pixelbild. Bei 1080i50 und in der
      Skalierung ist das der Unterschied zwischen sauber und ausgefranst.
- [ ] **Wer bedient?** Im PoC bedient jemand die Engine; Ross muss im Störungsfall trotzdem
      besetzt übernehmen können. Das muss die Regie mittragen, nicht nur aushalten.

### 2.5 Was die Engine ausdrücklich **nicht** ist
- **Keine Entscheidung gegen Ross CG.** Im PoC fährt die Engine und Ross hält den Rückfall; über
  eine Ablösung ist damit nichts gesagt. Diese Frage stellt sich nach dem PoC – oder gar nicht.
- **Keine Virtual-Set- oder AR-Engine.** 2D-Grafik mit Key/Fill, das ist der Rahmen.
- **CasparCG ist hier keine Grafik-Engine**, sondern nur der Weg vom Browser auf SDI. Die Grafiken
  sind oGraf-Komponenten.

---

## 3. Proof of Concept: was bewiesen werden soll

Damit am Ende eine Entscheidung möglich ist und nicht eine Geschmacksfrage, gehören die Kriterien
**vor** den Start festgelegt. Vorschlag:

| Frage | Woran man es sieht |
|---|---|
| **Hält die Technik?** | Über die PoC-Dauer kein Ausfall auf Sendung, der auf die Engine zurückgeht. Jeder Zwischenfall wird protokolliert – auch der, der niemandem aufgefallen ist. |
| **Reicht die Bildqualität?** | Key/Fill sauber, keine Kantenartefakte, Bewegungen ruckelfrei in 1080i50. Abnahme durch die Technik, nicht durch den Erbauer. |
| **Ist es bedienbar?** | Jemand, der die Anlage **nicht** gebaut hat, fährt eine Sendung nach Betriebsblatt. Das ist der härteste und wichtigste Punkt. |
| **Genügt es dem Design?** | Grafiken nach SRF-Designhandbuch, abgenommen vom Design-Team. |
| **Wie viel Aufwand macht eine neue Grafik?** | Zeit von der Anforderung bis auf Sendung – **gemessen** und dem Aufwand für dieselbe Grafik in Ross gegenübergestellt. Das ist das eigentliche Argument. |
| **Trägt der Rückfall auf Ross?** | Die Umschaltung ist geübt und mindestens einmal unter Sendebedingungen geprobt – nicht erst im Ernstfall erprobt (Punkt 2.4). |
| **Lässt es sich übertragen?** | Zweitinstallation (Punkt 10) läuft nach Anleitung, ohne den Erbauer. |

### Rahmen des PoC
- [ ] **Dauer festlegen** – Vorschlag: von der Inbetriebnahme bis nach den Wahlen 2027, danach Entscheid.
- [ ] **Umfang festlegen.** Vorschlag in dieser Reihenfolge (Begründung in Punkt 2.4):
      **1. Bauchbinden** in einem der beiden Talks – Komponente erprobt, Ross als echter Rückfall,
      viele Wiederholungen pro Sendung;
      **2. Programmhinweise und Inserts** in beiden Talks;
      **3. Zahlengrafiken**, sobald eine Sendung sie braucht – grösster Abstand zu Ross, aber
      ohne Rückfall;
      **4. Wahlen 2027** als Lastfall.
- [ ] **Wer entscheidet** am Ende über Regelbetrieb oder Abbruch, und auf welcher Grundlage?
- [ ] **Rückfall benennen:** was passiert, wenn die Engine mitten in einer Sendung ausfällt? Muss
      vor der ersten Sendung schriftlich stehen, nicht erst danach.
- [ ] **Abbruchkriterium:** was muss passieren, damit der Versuch beendet wird? Ohne diesen Punkt
      läuft ein PoC erfahrungsgemäss endlos weiter.

---

## 4. Hardware: vorhandener Tower-PC

### Was gesetzt ist
- **Blackmagic DeckLink Duo 2** (4 Anschlüsse, paarweise als Ein- oder Ausgang konfigurierbar)
  → Kanal 1: Key + Fill, Kanal 2: Fill Vollbild/Videowand. PCIe-Steckplatz mit genügend Lanes.
- **Studio-Referenz** (Black Burst oder Tri-Level) an den REF-Eingang der Duo 2.
- **Netzanschluss im Produktionsnetz**, kabelgebunden, kein WLAN.

### Noch zu prüfen am vorhandenen Gerät
- [ ] CPU und RAM: Richtwert ab 6 Kernen und 16 GB. Gleichzeitig laufen mehrere Browser-Renderer
      (CasparCG mit zwei HTML-Seiten, ggf. OBS), ein Container, die Python-Dienste und Companion.
- [ ] GPU: für CasparCG und die Renderer sinnvoll (CasparCG verlangt OpenGL 4.5). Bei NVIDIA den
      passenden Treiber einplanen (Punkt 6.1); AMD ist unter Linux unkomplizierter, weil der
      Treiber im Kernel sitzt. **Welches Modell genau, zuerst feststellen**
      (`lspci -nn | grep -Ei 'vga|3d|display'`): NVIDIA mit proprietärem Treiber ist auf AlmaLinux
      unkritisch, eine sehr neue AMD- oder Intel-GPU kann am älteren Mesa-Stand scheitern. Das ist
      ein Prüfpunkt für Etappe 1, Schritt 1 – vor der Installation, nicht danach.
- [ ] SSD: 500 GB reichen deutlich. Wichtiger ist, dass **kein** Datenträger vollläuft
      (Protokolle, Downloads) – im Dauerbetrieb ein realer Ausfallgrund, siehe Punkt 9.
- [ ] Freier PCIe-Slot für die Duo 2 (und ob die Karte schon drin ist).
- [ ] Ein freier **USB-Anschluss**: fällt das Notebook aus, kann das Stream Deck direkt an den
      Rechner – Companion läuft dort ja schon, Satellite entfällt dann.
- [ ] Monitoranschluss für einen Arbeitsmonitor. Die Grafikausgänge gehen über **SDI**, nicht HDMI.
- [ ] Netzteil und Gehäuselüftung für Dauerlast. Die Kiste läuft künftig nicht stundenweise,
      sondern über Tage.
- [ ] **Geräusch:** steht der Rechner im Studio oder in Hörweite der Regie? Dann Lüfter prüfen.
- [ ] An der **USV** bzw. an einer abgesicherten Phase.

### Für den Regelbetrieb, nicht für den PoC
- [ ] **Rack statt Tower.** Ein Tower im Studio-Technikraum geht für einen Versuch; eine feste
      Einrichtung gehört in ein 19"-Gehäuse an einen definierten Platz mit Patchung und Beschriftung.
- [ ] **Fest gepatchte SDI-Leitungen** zum Kayenne, nicht fliegend verkabelt. Belegung dokumentieren.
- [ ] **Identischer Reserverechner** (Punkt 9).

### Entscheid zur Installation
- [ ] Datenträger wird **neu aufgesetzt** – vorher sichern, was noch gebraucht wird.
- [ ] **Rechnername**: nicht `ograf`, sondern mit Studio-Bezug, z. B. `grafik-bern` oder
      `ograf-bern`. Beim zweiten Studio ist man sonst beim Umbenennen. Der Name steckt in der
      Adresse `http://grafik-bern.local:8795/` (Punkt 7).
- [ ] Benutzerkonto festlegen, **automatische Anmeldung** einschalten – der Rechner muss nach dem
      Einschalten ohne Tastatureingabe bis zum Desktop kommen.
- [ ] Festplattenverschlüsselung **aus**. Sonst steht der Rechner nach einem Stromausfall bei der
      Passwortabfrage und kommt nicht von selbst hoch.
- [ ] Zugang für die Technik: wer kommt im Störungsfall auf die Maschine? (Punkt 9)

---

## 5. Betriebssystem: AlmaLinux

**Entschieden:** AlmaLinux 9.x. Vorher war CachyOS geplant; mit der Vorgabe, dass Defender und der
Rapid7-Agent auf die Maschine müssen (Punkt 6.5), fiel das weg – beide unterstützen Arch nicht.
AlmaLinux ist bei beiden Herstellern offiziell gelistet.

AlmaLinux ist ein RHEL-Nachbau: kein rollendes System, sondern eine Enterprise-Distribution mit
zehn Jahren Lebenszyklus, festem Kernel innerhalb einer Punktversion und Sicherheitsupdates
dazwischen. Für eine Maschine, die täglich auf Sendung ist, passt das vom Charakter her besser als
ein rollendes System – und die IT betreut es wie jede andere Server-Maschine im Haus. Bei mehreren
Studios (Punkt 10) zählt das doppelt.

### 5.1 Grundeinrichtung

- **Version:** AlmaLinux **9.x**. Nicht 10 – der Blackmagic-Treiber ist dort nicht getestet
  (Punkt 5.3).
- **Desktop:** GNOME, wie auf dem anderen Produktionsrechner – gleiche Bedienung, weniger
  Überraschungen. Defender unterstützt den Desktop-Einsatz ausdrücklich unabhängig von der
  Desktop-Umgebung (Punkt 6.5).
- **EPEL aktivieren** (`dnf install epel-release`). Ohne EPEL fehlt `dkms`, und damit lässt sich
  der Blackmagic-Treiber nicht installieren. Das ist der erste Schritt, nicht ein Nachtrag.
- **Kernel:** bleibt, was die Punktversion mitbringt. Damit entfällt das grösste Betriebsrisiko des
  alten Plans – dass das Blackmagic-DKMS-Modul nach einem Kernel-Update nicht mehr baut. Ein
  zweiter Kernel als Rückfall im Bootmenü ist nicht nötig.
- **Secure Boot aus.** Ein unsigniertes Fremdmodul lädt die RHEL-Familie bei aktivem Secure Boot
  nicht; der Blackmagic-Treiber ist genau das. Die Alternative wäre, das Modul bei jedem Neubau mit
  einem eigenen MOK-Schlüssel zu signieren – für eine Maschine, die ohne Eingabe hochkommen soll,
  ist «aus» die pragmatische Wahl, passend zum Entscheid gegen Festplattenverschlüsselung (Punkt 4).
- **Snapshots über LVM-Thin.** Btrfs ist in der RHEL-Familie nicht der Standardweg. LVM-Thin-Snapshots
  leisten dasselbe, sind aber nicht so fertig eingerichtet wie Btrfs mit Snapper: das muss bei der
  Partitionierung **bewusst angelegt** werden, sonst steht man später ohne da. Der Grundsatz bleibt:
  vor jedem Update ein Snapshot – im Dauerbetrieb die wichtigste einzelne Massnahme.
- **Energieverwaltung:** Bildschirmschoner, Standby und Festplatten-Ruhezustand **aus**. Ein
  Rechner, der in den Standby geht, nimmt die SDI-Ausgabe mit.
- **Determinismus statt Spitzenleistung:** `tuned-adm profile latency-performance`. Das setzt
  Governor, C-States und Scheduler-Parameter in einem Schritt – dokumentiert und unterstützt. Für
  eine Grafik-Engine zählt, dass kein Frame zu spät kommt, nicht der Durchsatz.
- **Zeit:** NTP muss laufen (`chrony`, Zeitzone Europe/Zurich). Eine falsche Uhr führt zu falschen
  «Stand»-Angaben in datengetriebenen Grafiken.

### 5.2 Was das kostet – der ehrliche Teil

Der Preis für die reguläre Unterstützung der Agenten fällt bei der Medien-Software an. Beides ist
Ubuntu-Software, und das ist **Arbeit vor der ersten Sendung**, nicht während:

- **CasparCG.** Die offiziellen Linux-Builds und die Anleitung für den headless Betrieb sind auf
  Ubuntu 22.04/24.04 gebaut und getestet; für die RHEL-Familie gibt es keine Aussage. Zwei Wege:
  das **offizielle Docker-Image** `casparcg/server` – Docker steht wegen Grist ohnehin auf der
  Liste – oder selbst bauen. Beim Container ist die Durchreichung der DeckLink-Karte der Knackpunkt:
  Gerät und Host-Treiber müssen hinein. Rechenleistung kostet der Container nicht, Docker ist
  Namensraum-Trennung und keine Virtualisierung.
- **OBS.** Offiziell gibt es Ubuntu-PPA und Flatpak; DeckLink aus einem Flatpak heraus ist mühsam.
  Das macht Punkt 13.5 zur Entscheidung statt zur Option: geht die Ausgabe über CasparCG, fällt OBS
  am besten ganz weg. Weniger Dienste, weniger was ausfallen kann.
- **Kein AUR.** Was nicht in AppStream oder EPEL liegt, wird von Hand gebaut oder containerisiert:
  CasparCG, Companion, der Blackmagic-Treiber. Umso wichtiger wird das Installationsskript aus
  Punkt 6.2 – hier ist es keine Kür, sondern die Voraussetzung dafür, dass das Ganze übertragbar
  bleibt (Punkt 10).
- **Python.** AlmaLinux 9 bringt 3.9 als Standard, 3.11/3.12 als zusätzliche Pakete. Die
  Startskripte müssen auf den richtigen Interpreter zeigen (Punkt 6.1 verlangt 3.11+).
- **Grafikkarte.** Ein älterer Mesa-Stand kann bei einer sehr neuen AMD- oder Intel-GPU zum Problem
  werden; bei NVIDIA mit dem proprietären Treiber ist AlmaLinux unkritisch. Welche Karte im Tower
  steckt, ist noch offen (Punkt 4).
- **Defender Vulnerability Management** wird auf AlmaLinux laut Microsoft derzeit *nicht*
  unterstützt. Falls die IT genau das aus Defender haben will, ist das eine Rückfrage wert.

### 5.3 Blackmagic-Treiber auf AlmaLinux

Es gibt einen RPM-Weg – der Tarball von Blackmagic enthält `rpm/x86_64/`. Die Reihenfolge ist aber
heikel, und drei Dinge stehen in keiner Anleitung:

1. **`dkms` kommt aus EPEL**, nicht aus den Basis-Paketquellen (Punkt 5.1). Ohne aktiviertes EPEL
   bricht die Installation des RPM an einer unauflösbaren Abhängigkeit ab. Der wahrscheinlichste
   erste Fehlschlag.
2. **Kernel-Header müssen exakt zum laufenden Kernel passen** – also
   `dnf install kernel-devel-$(uname -r)`, nicht `dnf install kernel-devel`. Letzteres holt die
   neueste Version, die nach einem Update neuer sein kann als der gestartete Kernel; dann schlägt
   der DKMS-Build mit «kernel header version does not match» fehl. Ein mehrfach berichteter Fehler.
3. **Secure Boot muss aus** (Punkt 5.1).

Danach: RPM installieren (die Pakete sind nicht signiert, also `--nogpgcheck`), den Dienst
**`DesktopVideoHelper.service` von Hand aktivieren** – er wird deaktiviert ausgeliefert und ohne
ihn arbeitet die Karte nicht –, mit `dkms status` prüfen, dass das Modul gebaut wurde, und mit
`BlackmagicFirmwareUpdater status` die Firmware der Duo 2 gegen den Treiber abgleichen. Eine Karte,
die länger lag, braucht hier oft ein Update samt Neustart. **Das gehört vor die erste Sendung, nicht
auf den Sendetag.**

**Der Prüfpunkt, der über die Variante entscheidet: die Versionspaarung.** Dass der Kernel
stillsteht, nimmt das *wiederkehrende* Risiko weg – nicht die *einmalige* Suche nach der passenden
Kombination. In Foren berichten Anwender, dass Rocky 8.5 mit Desktop Video 12.3 lief, mit 12.8 aber
nicht, und auf Rocky 9.5 schlug der DKMS-Build von 14.2a1 fehl. Treiberversion und
Betriebssystem-Punktversion müssen also **einmal** zusammengesucht und dann **festgehalten** werden
(Punkt 11, Etappe 1). Findet sich keine laufende Paarung, ist das das Abbruchkriterium – dann wäre
Ubuntu LTS der Weg, wo CasparCG, OBS und der Treiber alle offiziell zu Hause sind.

**Eine Einschränkung, die wir im Auge behalten:** Im Readme von Blackmagic Desktop Video 16.2 steht
**Rocky Linux** in der Liste der getesteten Plattformen, AlmaLinux nicht. Technisch sind beide
RHEL-9-Nachbauten und dasselbe RPM läuft mit hoher Wahrscheinlichkeit auf beiden – aber wenn der
Treiber beim Test in Etappe 1 Zicken macht, ist ein Gegentest auf Rocky der erste Versuch, bevor
man weiter sucht.

### 5.4 Updates im Dauerbetrieb (statt eines einmaligen Freeze)
Für die Wahlnacht galt: vier Wochen vorher keine Updates mehr. Als Engine braucht es eine Regel,
die immer gilt:

- Updates nur in **vereinbarten Wartungsfenstern**, nie am Sendetag. Auf AlmaLinux sind das
  seltener und kleinere Updates als auf einem rollenden System – aber ein Sprung auf die nächste
  Punktversion (9.5 → 9.6) bringt einen neuen Kernel mit und ist deshalb kein Routine-Update,
  sondern ein geplanter Eingriff mit Funktionsprobe der ganzen Kette.
- **Vor** dem Update Snapshot, **nach** dem Update Funktionsprobe über die ganze Kette
  (Punkt 11, Schritt 16) – besonders Duo 2 und CasparCG.
- **Freeze vor Grossereignissen:** Session, Abstimmungssonntag, Wahlsonntag. Datum jeweils
  festlegen und einhalten.
- **Ausnahme, die nicht in der Hand der Technik liegt:** Defender und der Rapid7-Agent
  aktualisieren sich selbst (Punkt 6.5). Ob der Freeze auch für sie gilt, entscheidet die IT.
- Wer darf aktualisieren? Im Dauerbetrieb nicht mehr «wer gerade davorsitzt». Gehört in Punkt 9.

---

## 6. Benötigte Software (über den AlmaLinux-Standard hinaus)

### 6.1 Aus AppStream und EPEL

**EPEL muss zuerst aktiviert sein** (`dnf install epel-release`) – mehrere Pakete hier stehen nicht
in den Basis-Paketquellen.

| Paket | Wofür |
|---|---|
| `python3.11` (oder `python3.12`) | Grafik-Server, Daten-API, Datenabgleich. **Nicht** der Standard `python3` (3.9). Startskripte auf den richtigen Interpreter zeigen lassen. Weitere Python-Pakete braucht es nicht. |
| `dkms` *(EPEL)* | Voraussetzung für den Blackmagic-Treiber. Ohne EPEL nicht vorhanden. |
| `kernel-devel-$(uname -r)`, `kernel-headers`, `gcc`, `make`, `elfutils-libelf-devel` | zum Bauen des DKMS-Moduls. Version muss zum laufenden Kernel passen (Punkt 5.3). |
| `podman` + `podman-compose` (oder `docker-ce` vom Hersteller-Repo) | trägt den Grist-Container (Punkt 13.1) und ggf. CasparCG (Punkt 5.2). Podman ist auf AlmaLinux der mitgelieferte Weg. |
| `firefox` (oder `chromium` aus EPEL) | Menü, Web-Controller, Recherche-Seite, Grist-Oberfläche |
| `openssh-server` | Fernwartung durch die Technik |
| `avahi` + `nss-mdns` *(EPEL)* | macht den Rechner als `grafik-bern.local` auffindbar |
| `git`, `unzip`, `tar` | Projektordner und Sendungspakete holen |
| `tuned` | Profil `latency-performance` für gleichmässige Frameausgabe (Punkt 5.1) |
| `lvm2` | LVM-Thin-Snapshots vor Updates (Punkt 5.1) |
| NVIDIA-Treiber aus dem **NVIDIA-CUDA-Repo** oder ELRepo (`kmod-nvidia`) | nur bei NVIDIA-Karte. Nicht aus EPEL. |

`obs-studio` steht **nicht** in dieser Liste: auf AlmaLinux gibt es kein offizielles Paket (Punkt
5.2). Falls OBS gebraucht wird, kommt es als Flatpak – dann aber mit der DeckLink-Einschränkung.
Zuerst Punkt 13.5 entscheiden.

### 6.2 Vom Hersteller bzw. von Hand

| Software | Quelle | Bemerkung |
|---|---|---|
| **Blackmagic Desktop Video** (Treiber + Setup) | RPM aus dem Tarball von Blackmagic, `rpm/x86_64/` | Installation und Fallstricke in **Punkt 5.3**. Duo 2 im Desktop Video Setup auf das Profil mit **Anschlusspaaren** stellen |
| **CasparCG Server** | Docker-Image `casparcg/server` **oder** selbst bauen | Kein RPM vorhanden (Punkt 5.2). Beim Container die DeckLink-Karte durchreichen. Das Startskript findet CasparCG selbst und startet es mit `Komponenten/_server/casparcg/casparcg.config` |
| **Bitfocus Companion 5.x** | AppImage bzw. Linux-Tarball von Bitfocus | läuft **auf diesem Rechner**. Satellite-API einschalten, Konfiguration aus `Komponenten/_server/companion/` importieren (Punkt 7) |

Für den Schritt ins nächste Studio: diese Installation gehört in ein **Installationsskript**, damit
sie wiederholbar ist. Auf AlmaLinux ist das keine Kür – ohne AUR ist das Skript die einzige Stelle,
an der die Handarbeit festgehalten wird. Solange sie nur in diesem Dokument steht, ist sie nicht
übertragbar (Punkt 10).

### 6.3 Nicht als Paket: ins Projekt zu legen
- **SRF-Schrift** nach `Komponenten/_gemeinsam/fonts/` – lizenzpflichtig, nicht im Repo. Bei einer
  festen Einrichtung zu klären: deckt die Lizenz einen Produktionsrechner im Studio ab?
- **Kantonswappen** `ZH.svg` … `JU.svg` nach `Komponenten/_gemeinsam/wappen/`.
- **Logos und Signets als Vektorgrafik** (SVG) in `Komponenten/_gemeinsam/`. Keine PNG-Logos:
  in der Skalierung auf 1080i50 franst das sichtbar aus.
- **Grist-API-Schlüssel** nach `~/.grist_api_key` (`chmod 600`).
- **Polis-API-Schlüssel** nach `~/.polis_api_key` (`chmod 600`) – seit 01.12.2026 gesetzt, nicht optional.
- **Grist-Dokument** importieren und die Dokument-ID in `Daten/Datenbank/grist_config.json`
  nachtragen – sie ändert sich beim Import.

### 6.4 Was **nicht** gebraucht wird
- **CasparCG als Template-Player:** nein. CasparCG spielt nur die Renderer-Seiten des
  Grafik-Servers ab und schiebt sie auf SDI.
- **OneDrive-Client:** gibt es für Linux nicht offiziell. Der Projektordner kommt über Git auf den
  Rechner. Für eine feste Einrichtung ist Git ohnehin der richtige Weg – OneDrive ist kein
  Verteilweg für Produktionssoftware.

### 6.5 Vorgaben der IT: Endpoint-Schutz

Zwei Agenten sind von der IT gesetzt und stehen nicht zur Wahl:

- **Microsoft Defender for Endpoint** (`mdatp`)
- **Rapid7 Insight Agent** (`ir_agent`)

In 6.1 gehören sie nicht: in AppStream und EPEL stehen sie nicht, sie kommen als RPM vom
Hersteller. Formal also 6.2, von Hand.

**Auf AlmaLinux sind beide offiziell unterstützt** – Microsoft listet AlmaLinux 8.4+ und 9.2+,
Rapid7 führt Alma, Rocky und RHEL in derselben Tabelle. Das war der Grund für den Wechsel von
CachyOS: Arch und seine Ableitungen stehen bei keinem von beiden drin, und Microsoft formuliert
seine Liste ausdrücklich als abgeschlossen – nicht aufgeführte Distributionen sind nicht
unterstützt, **auch wenn sie von einer unterstützten abgeleitet sind**. Mit AlmaLinux ist der
Endpoint-Schutz regulär statt eine dokumentierte Lücke (Punkt 5).

Ergänzend, weil es in der Diskussion aufkam: Microsoft hat die Unterstützung im Oktober 2026 auf
Linux-**Desktops** ausgeweitet, und die Dokumentation sagt dazu, alle für Server unterstützten
Distributionen seien auch auf dem Desktop unterstützt, **unabhängig von der Desktop-Umgebung**.
Das ist für uns relevant: ältere Dokumentationsstände bezeichneten Workstation- und
Desktop-Varianten als nicht unterstützt, was diese Maschine mit GNOME und automatischer Anmeldung
betroffen hätte. Dieser Vorbehalt ist weg.

**Lizenz:** Defender auf Linux-Desktops ist ein reines Unternehmensprodukt und verlangt laut
Microsoft **Defender for Endpoint Plan 2** oder **Microsoft 365 E5/E7**. Eine kostenlose Stufe gibt
es nicht. Im Haus ist entsprechend lizenziert, die Vorgabe ist also umsetzbar. Offen bleibt nur die
Zuordnung: Defender for Endpoint wird **pro Benutzer oder pro Gerät** lizenziert, und diese Maschine
ist ein Gerät ohne persönlichen Benutzer – sie meldet sich automatisch an einem technischen Konto an
(Punkt 4). Welche Lizenz sie abdeckt, sagt die IT in einem Satz (Punkt 13.11).

**Die Agenten laufen, aber mit Auflagen:**

- **Ausnahmen eintragen, bevor die erste Sendung läuft:** Projektordner, `Komponenten/`,
  Medienordner, CasparCG und das Renderer-Cache-Verzeichnis. Ein Echtzeit-Scanner, der bei jedem
  Dateizugriff mitliest, kostet Frames. Auf 1080i50 ist das sichtbar, nicht theoretisch.
- **Quarantäne ist ein Sendungsrisiko.** Beide Agenten können Dateien blockieren oder wegsperren.
  Ein Fehlalarm auf dem selbst gebauten CasparCG oder auf dem Blackmagic-DKMS-Modul nimmt die
  SDI-Ausgabe mit. Es braucht einen **benannten Kontakt bei der IT und einen Weg, eine Datei am
  Sendetag in Minuten freizugeben** – nicht über ein Ticket mit Tagesfrist.
- **Beide telefonieren nach Hause** (Punkt 7.4, Punkt 12.3). Wer die ausgehende Verbindung eng auf
  BFS und Polis zieht, sperrt die Agenten mit aus. Dann melden sie nichts mehr und der Schutz steht
  nur noch auf dem Papier.
- **Nach jedem Kernel-Update prüfen, ob die Agenten noch laufen** – zusammen mit der Funktionsprobe
  der Duo 2 (Punkt 11, Schritt 16). Auf AlmaLinux ist das seltener ein Thema als auf einem rollenden
  System, aber eine Punktversion (9.5 → 9.6) bringt durchaus einen neuen Kernel mit.
- **Last mit Agenten messen, nicht ohne.** Der PoC soll die Standfestigkeit zeigen (Punkt 3). Die
  Agenten gehören dabei mitlaufend gemessen; schaltet man sie für den Test ab, misst man eine
  Maschine, die es im Betrieb nicht gibt.

---

## 7. Ports und Bedienung

### 7.1 Nur auf dem Rechner selbst (an `127.0.0.1` binden, nicht im Netz öffnen)

| Port | Dienst | Wer ruft an |
|---|---|---|
| **8790** | Daten-API (`wahlen_api.py`) | Grafik-Server |
| **5250** | CasparCG AMCP | Grafik-Server (lädt und aktualisiert die Renderer-Seiten) |
| 6250 | CasparCG Log-Port | nur zur Fehlersuche |

### 7.2 Im Firmennetz erreichbar (Freigabe nötig)

| Port | Dienst | Wer ruft an | Warum im Netz |
|---|---|---|---|
| **8795** | **Grafik-Server** | Browser am Notebook (Web-Controller, Recherche), iPad der Moderation | Bedienung – der zentrale Port |
| **16622** | **Companion Satellite** | Notebook, an dem das Stream Deck XL hängt | das Notebook meldet sein Stream Deck bei Companion an |
| 8000 | Companion-Weboberfläche | Notebook, zum Ändern der Tastenbelegung | optional; geht auch am Rechner selbst |
| **8484** | Grist (Container) | Redaktion am eigenen Rechner | nur nötig, **wenn Grist lokal läuft** (Punkt 13.1) |
| **22** | SSH | Technik zur Fernwartung | im Dauerbetrieb nicht optional, sondern nötig |

Unter Port 8795 hängt alles an einer Adresse:

```
http://<rechner>:8795/                     Menü
http://<rechner>:8795/controller…          Web-Controller (Bauchbinden, Programmhinweise,
                                           Kanton, Schweiz, National, Beteiligung, Auszählung)
http://<rechner>:8795/recherche            Recherche-Seite für die Moderation
http://<rechner>:8795/moderator            Touch-Bedienung für das iPad der Moderation
http://<rechner>:8795/sd/…                 Stream-Deck-Tasten (einfache HTTP-GETs)
http://<rechner>:8795/ograf/v1/            oGraf-Server-API
http://<rechner>:8795/renderer             CasparCG Kanal 1 (Key/Fill) bzw. OBS-Browserquelle
http://<rechner>:8795/renderer/wand        CasparCG Kanal 2 (Vollbild/Videowand)
```

Dafür steht im Startskript `GRAFIK_HOST="0.0.0.0"`, damit der Grafik-Server auf allen
Netzwerkschnittstellen hört und nicht nur lokal.

### 7.3 Companion liegt neben dem Grafik-Server – und das ist der Punkt

Companion läuft **auf diesem Rechner**. Alle Stream-Deck-Tasten zeigen deshalb auf
`http://127.0.0.1:8795/sd/…`: der Tastendruck geht **nicht** über das Netz. Über das Netz geht nur
die Strecke Stream Deck → Companion, nämlich Companion Satellite auf Port 16622.

```
Notebook (Bedienplatz)                oGraf-Rechner (Engine)
┌──────────────────────────┐          ┌───────────────────────────────────┐
│ Stream Deck XL (USB)     │          │ Companion 5.x                     │
│   └ Companion Satellite ─┼──16622──►│   └ Tasten → 127.0.0.1:8795/sd/…  │
│ Browser (Web-Controller) ├──8795───►│ Grafik-Server → CasparCG → SDI    │
└──────────────────────────┘          └───────────────────────────────────┘
```

Praktische Folge, und für eine Engine das entscheidende Argument: **bricht das Netz zum
Bedienplatz weg, läuft die Grafik auf Sendung weiter.** Die Automatik arbeitet weiter, nur die
Bedienung von aussen fehlt – und am Rechner selbst sind Menü, Controller und Companion noch
erreichbar. Mit Companion am Notebook wäre bei einem Netzausfall sofort alles stehen geblieben.

In der Companion-Konfiguration steht die Adresse des Grafik-Servers als **Base URL**
(`Komponenten/_server/companion/`, Anleitung im `LIESMICH.md` daneben). Sie muss auf
`http://127.0.0.1:8795` stehen, nicht auf eine IP-Adresse.

### 7.4 Ausgehend (Punkt 12)

| Port | Wofür |
|---|---|
| 443 (HTTPS) | BFS-Resultatdienst, opendata.swiss, Parlamentsdienste, Polis |
| 443 (HTTPS) | Defender for Endpoint und Rapid7 Insight Agent zu ihren Hersteller-Clouds (Punkt 6.5). Zieladressen liefert die IT. |
| 53 (DNS), 123 (NTP) | Namensauflösung und Uhrzeit |

### 7.5 Port 3000 bleibt frei
Port 3000 ist in meiner Umgebung durch die oGraf-Render-Ausgabe belegt. Die Engine nutzt 8790/8795
und kollidiert nicht – bei zusätzlichen Diensten daran denken.

---

## 8. Netz und Erreichbarkeit

Der Rechner steht im Produktionsnetz und muss von dort **angesprochen werden können**, sonst gibt
es keine Bedienung von aussen. Bedient wird über ein **angehängtes Notebook**, auf zwei Wegen:

1. **Web-Controller im Browser** – `http://grafik-bern.local:8795/` bzw. die IP. Damit laufen Menü,
   Controller und die Recherche-Seite für die Moderation.
2. **Stream Deck XL** per USB am Notebook, über **Companion Satellite**. Satellite meldet nur das
   Gerät bei Companion auf dem Rechner an; Belegung, Beschriftung und Tastenfarben kommen von dort.
3. **iPad am Moderationstisch** (an Wahlsonntagen, optional) – Safari auf
   `http://grafik-bern.local:8795/moderator`, als Symbol auf dem Home-Bildschirm. Der Moderator kann
   dort nur Hochrechnung National, Schweiz und Wahlbeteiligung abfahren; Daten, Einteilung und alle
   anderen Grafiken bleiben bei der Regie.

### Was dafür nötig ist
- [ ] **Feste IP-Adresse** oder DHCP-Reservierung auf die MAC-Adresse des Rechners. Die Adresse
      wird an zwei Stellen gebraucht: im Browser des Notebooks und in Satellite als Zielserver.
- [ ] **Rechnername im DNS** oder über mDNS (`avahi`), damit niemand sich eine IP merken muss.
- [ ] **Firewall auf dem Rechner:** **8795** und **16622** für das Produktionsnetz offen, dazu bei
      Bedarf 8000, 8484 und 22. Der Rest zu.
- [ ] **Gleiches Netzsegment** für Rechner und Notebook – oder ein Routing, das 8795 und 16622
      durchlässt. Kein WLAN mit Client-Isolation.
- [ ] Am Notebook: **Companion Satellite** installiert, Zielserver der oGraf-Rechner, Port 16622.
- [ ] Für das **iPad der Moderation**: ein WLAN im Produktionsnetz (kein Gäste-WLAN), das Port 8795
      zum Rechner durchlässt. Ein festes, inventarisiertes Gerät, kein privates Tablet. Falls die IT kein
      WLAN im Produktionsnetz zulässt: iPad per USB-C-Ethernet-Adapter ans Kabel.
- [ ] Am Notebook: **Elgato-Stream-Deck-Software deinstalliert oder beendet.** Läuft sie mit,
      greift sie sich das Gerät und Satellite sieht es nicht. Klassischer Stolperstein.
- [ ] Stream Deck XL an einem **ordentlichen USB-Anschluss** mit eigener Stromversorgung, kein
      passiver Hub – das XL zieht spürbar Strom.
- [ ] **IP, Name und VLAN dokumentieren.** Gehört ins Betriebsblatt, nicht in einen Chat.
- [ ] Die **Tastenbelegung liegt auf dem Rechner.** Nach jeder Änderung wieder nach
      `Komponenten/_server/companion/` exportieren und committen, sonst ist sie beim Neuaufsetzen weg.

### Wichtig für die IT
Der Grafik-Server hat **keine Anmeldung**. Wer die Adresse erreicht, kann Grafiken auf Sendung
schalten; dasselbe gilt für die Companion-Oberfläche auf Port 8000. Beides darf nur im internen
Produktionsnetz erreichbar sein – **kein** Zugang aus Gäste-WLAN, **keine** Weiterleitung von
aussen, **kein** Port-Forwarding.

Das gilt auch für das iPad der Moderation: Die Seite `/moderator` zeigt zwar nur wenige Tasten, die
Befehle dahinter sind aber dieselben offenen Adressen wie bei allen Controllern.

Dass die Engine künftig täglich auf Sendung ist, verschärft das: eine Fehlbedienung von einem
beliebigen Rechner im selben Netz wäre direkt im Programm sichtbar. Ob eine Zugangssicherung
nötig ist, gehört in den PoC-Entscheid (Punkt 13.8).

---

## 9. Dauerbetrieb: was eine Engine von einer Projektmaschine unterscheidet

Dieser Abschnitt ist neu gegenüber der Wahl-Planung und zugleich der Teil, an dem solche Vorhaben
in der Praxis scheitern.

### Muss vor der ersten Sendung stehen
- [ ] **Autostart über systemd.** Heute startet alles über ein Skript in einem Terminalfenster, das
      offen bleiben muss. Für eine Engine ist das keine Option: Daten-API, Grafik-Server, CasparCG
      und Companion gehören als **systemd-Dienste** eingerichtet, mit `Restart=on-failure` und
      Start **vor** der Desktop-Anmeldung. Der Rechner muss nach dem Einschalten von selbst
      betriebsbereit sein – auch nach einem Stromausfall um vier Uhr morgens.
- [ ] **Betriebsblatt** für den Bedienplatz: Einschalten, Funktionsprobe, Bedienung, was tun bei
      welcher Störung, wen anrufen. Eine Seite, am Platz, nicht im Repo.
- [ ] **Rückfall dokumentiert:** wie kommt die Sendung ohne die Engine über die Runden?
- [ ] **Wer ist zuständig?** Eine Engine braucht einen Betreiber, nicht einen Erbauer. Solange
      Störungen nur eine einzige Person beheben kann, ist das kein Regelbetrieb. Diesen Punkt
      früh klären – er entscheidet mehr über den Erfolg als jede technische Frage hier.
- [ ] **Protokolle begrenzen.** `journald` und die Dienste-Protokolle in
      `~/.local/state/` müssen rotieren. Eine Engine, die wochenlang läuft, schreibt eine
      vollgelaufene Platte – das ist der klassische Ausfall nach drei Monaten Ruhe.

### Sollte bald danach stehen
- [ ] **Monitoring.** Im Menü gibt es Statuslampen (Datenabgleich, CasparCG). Im Dauerbetrieb
      reicht das nicht: wer merkt, dass seit zwei Stunden kein Abgleich mehr läuft, wenn gerade
      niemand hinschaut? Mindestens eine Statusabfrage, die ein bestehendes Monitoring abholen kann.
- [ ] **Sicherung.** Zu sichern sind: Grist-Dokument bzw. Datenbank, Companion-Konfiguration,
      CasparCG-Konfiguration, Sendungspakete. Alles ausser den Daten gehört ins Git-Repo – dann ist
      die Sicherung ein Nebeneffekt und keine zusätzliche Aufgabe.
- [ ] **Reserverechner.** Ein Ausfall nimmt die ganze Grafik mit. Für den PoC genügt ein
      dokumentierter Rückfall; für den Regelbetrieb ein zweiter, identisch aufgesetzter Rechner,
      der im Störungsfall gepatcht wird. Dass das Aufsetzen wiederholbar ist (Punkt 6.2), ist
      hierfür die Voraussetzung.
- [ ] **Zwei Bedienplätze?** Companion nimmt mehrere Satellite-Verbindungen gleichzeitig an. Ein
      zweites Notebook mit eigenem Stream Deck (Regie und Redaktion, siehe `OFFENE_PUNKTE.md`) ist
      nur eine weitere Anmeldung auf 16622 – ohne Änderung am Rechner.
- [ ] **Schulung.** Mindestens zwei Personen ausser mir müssen eine Sendung fahren können. Das ist
      zugleich PoC-Kriterium (Punkt 3).

---

## 10. Übertragbarkeit: vom PoC Bern ins nächste Studio

Bern beweist nur dann etwas, wenn der Aufbau wiederholbar ist. Dafür muss von Anfang an gelten:

- **Nichts Studio-spezifisches fest im Code.** IP-Adressen, Kanalbelegung, Aux-Nummern,
  Sendungsnamen gehören in **eine** Konfigurationsdatei, nicht in Skripte und Komponenten verteilt.
- **Installation als Skript oder PKGBUILD**, nicht als Anleitung zum Abtippen (Punkt 6.2).
- **Alles im Git-Repo:** Engine, Sendungspakete, Companion-Export, CasparCG-Konfiguration,
  Betriebsblatt. Was nur auf der Maschine existiert, ist beim nächsten Studio verloren.
- **Dokumentation für Fremde.** Die bestehenden README-Dateien sind so geschrieben, dass jemand
  ohne Vorwissen sie abarbeiten kann – dieser Anspruch muss bleiben, auch wenn es mühsam ist.
- **Zweitinstallation als Prüfung:** die Engine einmal von jemand anderem nach Anleitung aufsetzen
  lassen, bevor über das Ausrollen entschieden wird. Was dabei auffällt, ist die eigentliche
  Mängelliste.

---

## 11. Etappen und Arbeitsschritte

### Etappe 1 – Maschine aufsetzen
1. Tower prüfen (Punkt 4), Duo 2 einbauen, Referenz anlegen, Platz und Patchung klären. **Dabei
   die Grafikkarte feststellen** – sie entscheidet, ob der Mesa-Stand von AlmaLinux 9 reicht
   (Punkt 5.2).
2. **AlmaLinux 9.x installieren:** GNOME, automatische Anmeldung, **LVM-Thin bewusst anlegen**
   (sonst später keine Snapshots), Secure Boot im BIOS aus, Energieverwaltung aus,
   `tuned-adm profile latency-performance`, `chrony`. Dann **EPEL aktivieren** (Punkt 5.1).
3. Netz einrichten: feste IP, Rechnername, Firewall – mit der IT (Punkt 8).
4. **Blackmagic-Treiber als erstes testen, vor allem anderen** (Punkt 5.3):
   `kernel-devel-$(uname -r)`, RPM mit `--nogpgcheck`, `DesktopVideoHelper.service` aktivieren,
   `dkms status` prüfen, Firmware abgleichen, Duo 2 im Desktop Video Setup auf Anschlusspaare.
   **Die laufende Paarung aus Treiber- und AlmaLinux-Version festhalten.** Läuft keine, ist das das
   Abbruchkriterium – dann Gegentest auf Rocky, danach Ubuntu LTS (Punkt 5.3).
5. **CasparCG paketieren oder containerisieren** und mit der Duo 2 auf SDI testen (Punkt 5.2). Das
   ist der zweite Brocken dieser Etappe und gehört nicht nach hinten geschoben.
6. Restliche Software installieren (Punkt 6), Python 3.11 einrichten und die Startskripte darauf
   zeigen lassen.
7. **Defender und Rapid7 installieren** (Punkt 6.5), Ausnahmen eintragen, ausgehende Freigabe
   prüfen – danach die Blackmagic- und CasparCG-Kette noch einmal testen.
8. Projektordner über Git holen, Skripte ausführbar machen, Datenbank entpacken.
9. Datenquelle aufsetzen: Grist-Container bzw. Zugriff auf das zentrale Grist, API-Schlüssel,
   `grist_sync.py setup`.
10. **Alles Gemachte ins Installationsskript schreiben** (Punkt 6.2). Ohne AUR ist das die einzige
    Stelle, an der die Handarbeit festgehalten wird – sonst ist sie beim nächsten Studio weg.

### Etappe 2 – Grafik auf Sendung bringen
7. Anlage ohne SDI starten, Menü und Controller lokal prüfen.
8. Companion auf dem Rechner einrichten: Konfiguration importieren, Base URL auf
   `http://127.0.0.1:8795`, Satellite-API einschalten. Dann am Notebook Satellite installieren
   und das Stream Deck anmelden (Punkt 8).
9. Bedienung vom Notebook prüfen: Web-Controller **und** jede Stream-Deck-Seite.
10. CasparCG und SDI: Key/Fill am Kayenne, Vollbild über Aux
    (siehe `Komponenten/_server/casparcg/LIESMICH.md`). Keyer- und Eingangsbelegung **neben Ross**
    festlegen (Punkt 2.4). Abnahme der Bildqualität durch die Technik.
11. **Bauchbinde fertig machen:** Design gegen die Ross-Ausgabe abgleichen, Logos als SVG
    einbauen, vom Design abnehmen lassen. Mit der Redaktion den Grist-Ablauf für die Gästeliste
    einüben.
12. **Umschaltung auf Ross proben**, bevor die erste Sendung läuft (Punkt 2.4).
13. **Erste echte Sendung:** Bauchbinden laufen auf der Engine, Ross hält den Rückfall.
    Danach auswerten, bevor eine zweite Grafikart dazukommt.

### Etappe 3 – Betriebsfähig machen und ausweiten
14. systemd-Dienste und Autostart (Punkt 9), Protokollrotation, Betriebsblatt schreiben.
15. Zwei weitere Personen einweisen, mit ihnen je eine Sendung fahren.
16. **Funktionsprobe als Checkliste** festschreiben – dieselbe Liste nach jedem Update:
    Duo 2 erkannt, CasparCG läuft, Key/Fill am Kayenne, Stream Deck verbunden, Datenabgleich aktiv.
17. Programmhinweise und Inserts dazunehmen, dann die zweite Sendung. Spätestens hier zeigt sich,
    ob die Trennung Engine/Sendungspaket (Punkt 1) trägt – oder ob doch an der Engine geschraubt
    werden muss.
18. Erste **Zahlengrafik**, sobald eine Sendung eine braucht. Hier ohne Rückfall: vorher
    entscheiden, ob die Sendung ohne sie auskommt.

### Etappe 4 – Wahlen 2027 als Lastfall
19. Wünsche der Entscheider aus dem Parallellauf aufnehmen und abgrenzen (Punkt 13.2).
20. **Polis-Zugang beantragen und testen** (Punkt 12.2) – der kritische Pfad, deshalb als Erstes
    in dieser Etappe, nicht als Letztes.
21. **Schnelleingabe für den Operator bauen**: Eingabemaske, Vorrang-Regel, Anzeige der Quelle,
    Plausibilitätsprüfung (Punkt 2.3). Mit dem Operator durchspielen, der sie am Wahltag bedient.
22. Internetfreigaben testen, mit der **BFS-Testumgebung**, nicht erst am Wahltag (Punkt 12.1).
23. Historie laden (`historie_laden.py`), Schriften und Wappen einlegen.
24. Durchlauf mit den BFS-Testdaten Stand 1 bis 3 (`Daten/BFS-Testdaten/`), **einmal davon mit
    abgeschaltetem Polis-Zugang** – damit der Rückfall auf die Handeingabe geprobt ist.
25. Update-Freeze setzen, Wahlnacht fahren, Zwischenfälle protokollieren.

### Etappe 5 – Entscheid
26. PoC-Kriterien (Punkt 3) auswerten, Mängelliste aus der Zweitinstallation (Punkt 10).
27. Entscheid: Regelbetrieb Bern, Ausrollen auf weitere Studios, oder Abbruch.

---

## 12. Internetzugang und Datenquellen

### 12.1 BFS-Resultatdienst – echtes Internet, ausgehend HTTPS

Ablauf beschrieben in [Daten/Schnittstelle_BFS_Wahlen_Schema.md](Daten/Schnittstelle_BFS_Wahlen_Schema.md):
Der Rechner fragt zuerst die CKAN-API ab, welche Dateien gerade gültig sind, und lädt dann die
Resultate. **Feste Datei-URLs gibt es nicht** – bei einem Serverausfall schaltet das BFS auf einen
Ersatzserver und passt die Adressen in der API an. Eine Freigabe auf einzelne IP-Adressen greift
darum zu kurz; es braucht die Hostnamen.

| Ziel | Wofür |
|---|---|
| `ckan.opendata.swiss` | CKAN-API: welche Dateien sind aktuell |
| `ckan.ogdch-abnahme.clients.liip.ch` | dieselbe API auf der **Test**-Umgebung |
| `ogd-static.voteinfo-app.ch` | die eigentlichen Resultatdateien (JSON/CSV) |
| `dam-api.bfs.admin.ch` | Downloads beim BFS |
| `www.pxweb.bfs.admin.ch` | Parteistärke seit 1971 (einmalig, für die Recherche) |
| `ws.parlament.ch` | Ratsmitglieder seit 1848, Parlamentsdienste (einmalig) |
| `bfspoku.github.io`, `github.com` | BFS-Doku, Testdaten, Referenzcode – und das eigene Repo |

Ausgehend **Port 443**. Ein HTTP-Proxy ist möglich, muss aber vorher getestet werden; die Skripte
nehmen `http_proxy`/`https_proxy` aus der Umgebung.

**Stolperstein HTTPS-Prüfung:** Bricht das Firmennetz HTTPS auf und setzt ein eigenes Zertifikat
ein, scheitert der Download mit `CERTIFICATE_VERIFY_FAILED`. Dann das Firmen-Root-Zertifikat als
`.pem` von der IT geben lassen und mit `--ca-datei` übergeben. Die Zertifikatsprüfung **nie**
abschalten.

### 12.2 Polis (SRF) – kein Internet, sondern internes Netz

Seit dem Entscheid vom **01.12.2026 ist Polis die Hauptquelle der Wahlsendung** (Punkt 2.3). Damit
ist dieser Zugang kein Nebenschauplatz mehr, sondern **kritischer Pfad**: ohne ihn fehlen am
Wahlsonntag die Zahlen.

`polisapi.media.int` liegt auf einer **internen** Domain. Das ist keine Internetfreigabe, sondern
Routing und Namensauflösung ins Media-Netz, plus ein **AuthKey** (siehe [Referenz/polis/](Referenz/polis/)).
Mit der IT zu klären, und zwar früh:

- [ ] Ist `polisapi.media.int` aus dem Netzsegment des Rechners erreichbar (DNS + Routing)?
      **Früh beantragen und früh testen** – nicht im Monat vor der Wahl.
- [ ] Gültiger AuthKey für 2027 – wer gibt den heraus, und wie lange ist er gültig?
- [ ] Schlägt der Zugang aus dem Produktionsnetz überhaupt durch, oder braucht es eine zweite
      Netzwerkkarte bzw. eine Route? Das kann die Netzplanung aus Punkt 8 verändern.
- [ ] Welche Abfragen werden gebraucht (`Polis.Elections`, `Polis.Parties`, …) und wie oft darf
      abgefragt werden, ohne Polis zu belasten?

**Fällt Polis aus**, trägt die Handeingabe des Operators die Sendung (Punkt 2.3). Dieser Fall ist
nicht theoretisch und gehört ins Betriebsblatt.

### 12.3 Ausserdem ausgehend
- **DNS (53)** und **NTP (123)** müssen funktionieren.
- Zugang zu den **AlmaLinux-Paketquellen und EPEL** – für Updates in den Wartungsfenstern dauerhaft
  nötig, nicht nur beim Aufsetzen. Dazu das Hersteller-Repo für den NVIDIA-Treiber, falls gebraucht.
- Zugang zu **GitHub**, damit Engine und Sendungspakete über Git auf die Maschine kommen.
- Zugang zu den **Hersteller-Clouds von Defender und Rapid7** (Punkt 6.5). Ohne den melden die
  Agenten nichts und holen keine Signaturen – eine enge Freigabe nur auf BFS und Polis schaltet
  den Endpoint-Schutz faktisch aus.
- **Kein** eingehender Zugang aus dem Internet. Nirgends.

---

## 13. Offene Fragen und Entscheide

**13.1 Wo läuft Grist?** Lokal im Container (dann muss 8484 ins Netz, damit die Redaktion eingeben
kann) oder zentral auf dem bestehenden Grist? → **Zentral ist für eine Engine klar besser:** die
Redaktion arbeitet weiter, auch wenn der Grafik-Rechner neu startet oder gewartet wird. Bei
mehreren Studios ist eine zentrale Datenquelle ohnehin der einzige sinnvolle Weg.

**13.2 Die Wünsche aus dem Parallellauf vom 29.11.2026 – was genau ist gewünscht?** Sie sind das
stärkste Argument für das Vorhaben und zugleich das grösste Risiko für den Zeitplan: Wünsche, die
nur mündlich kursieren, wachsen. Aufschreiben, nach «für die Wahlnacht nötig» und «später»
trennen, und mit den Entscheidern bestätigen lassen – bevor gebaut wird.

**13.3 Welche Ross-Version und welches Umfeld?** «Ross CG» kann einiges heissen. Für die
Abgrenzung in Punkt 2.4 wäre zu wissen: welches System genau, wer baut heute die Templates, und
wie lange dauert dort eine neue Grafik heute wirklich? Das letzte ist die Zahl, gegen die der PoC
antritt – geschätzt statt gemessen nützt sie nichts. Und: **wer legt die Keyer- und
Eingangsbelegung am Kayenne fest**, wenn beide Systeme parallel liefern? (Punkt 2.4)

**13.3b Welche Quellen fragt der Operator ab?** Der Entscheid vom 01.12.2026 sagt «einige
Quellen» (Punkt 2.3). Welche genau – Polis, gfs.bern, Agenturen, Kantone? Davon hängt ab, ob die
Schnelleingabe nur ein Eingabefeld braucht oder auch eine Gegenüberstellung mehrerer Werte, aus
der er auswählt. Das ist ein spürbarer Unterschied im Aufwand.

**13.4 Wer bedient?** Regie, Grafik-Operator oder Redaktion? Davon hängt ab, wie die
Web-Controller und die Stream-Deck-Seiten aufgebaut werden – und wie viel die Engine selbst
entscheiden muss, statt bedient zu werden.

**13.5 OBS oder CasparCG für die Ausgabe?** Beides ist eingebaut. Läuft die SDI-Ausgabe über
CasparCG, wofür wird OBS noch gebraucht – Aufzeichnung, Stream, Rückfall? Für eine Engine ist
weniger besser: jeder Dienst, der nicht läuft, kann nicht ausfallen.

**13.6 Anbindung an den Sendungsablauf?** Ontime ist im Haus vorhanden und könnte Grafiken
auslösen, statt dass jemand drückt. Reizvoll, aber eine eigene Entwicklungsstufe – und nichts für
den PoC.

**13.7 Design-Abnahme:** Wer gibt die Grafiken frei? Der Abgleich gegen die Ross-Ausgabe ist
eingeplant (Punkt 2.4) – hilfreich wären die **Design-Vorlagen, aus denen die Ross-Templates
gebaut sind**, besonders die Logos als Vektordatei. Das erspart Messen am Standbild.

**13.8 Zugangssicherung:** Der Grafik-Server hat keine Anmeldung (Punkt 8). Für eine Maschine, die
täglich auf Sendung ist: so lassen und über das Netzsegment sichern, oder eine einfache
Anmeldung einbauen?

**13.9 Lizenz der SRF-Schrift** auf einem Produktionsrechner im Studio – geklärt? (Punkt 6.3)

**13.10 Name und Abgrenzung:** Das Repo heisst heute `oGraf-NationaleWahlen27` und die Skripte
`Wahlen 2027 starten.sh`. Wenn daraus die Engine für alle Sendungen aus Bern wird, braucht es
einen eigenen Ort für die Engine und einen pro Sendungspaket. Je früher getrennt, desto günstiger.

**13.11 Betriebssystem – entschieden, aber mit Restpunkten.** Es wird **AlmaLinux 9.x** (Punkt 5).
CachyOS ist damit vom Tisch: Defender und Rapid7 unterstützen Arch nicht, und die Lizenz für
Defender ist im Haus vorhanden, also ist die Vorgabe nicht verhandelbar. Offen bleibt:

- [ ] **Welche Defender-Lizenz deckt dieses Gerät ab?** Lizenziert wird pro Benutzer oder pro
      Gerät; diese Maschine hat keinen persönlichen Benutzer, sie meldet sich automatisch an einem
      technischen Konto an. Ein Satz von der IT genügt (Punkt 6.5).
- [ ] **Zieladressen für die ausgehende Freigabe** von Defender und Rapid7 (Punkt 7.4, Punkt 12.3).
- [ ] **Ausnahmeliste** für die Echtzeit-Scanner und der **benannte Kontakt** für eine Freigabe aus
      der Quarantäne am Sendetag (Punkt 6.5).
- [ ] **Versionspaarung Treiber/OS** – muss in Etappe 1 gefunden und festgehalten werden. Findet
      sich keine, ist das Abbruchkriterium erreicht: dann Gegentest auf Rocky Linux, danach Ubuntu LTS
      (Punkt 5.3).
- [ ] **CasparCG: Container oder selbst bauen?** Entscheidet sich beim ersten Test (Punkt 5.2).
- [ ] **Nutzt die IT Defender Vulnerability Management?** Das wird auf AlmaLinux derzeit nicht
      unterstützt (Punkt 5.2).
