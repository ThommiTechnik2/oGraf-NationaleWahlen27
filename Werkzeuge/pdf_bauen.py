#!/usr/bin/env python3
"""Markdown -> HTML -> PDF, ohne Fremdpakete.

Konvertiert eine Markdown-Datei in ein druckfertiges PDF. Gerendert wird mit
Microsoft Edge im Headless-Modus (Chromiums Druckausgabe) - genau damit war
auch die erste Fassung des PDF gebaut.

Aufruf:
    python3 Werkzeuge/pdf_bauen.py PROJEKT_oGraf-Rechner.md

Unterstuetzt den Markdown-Umfang, der in diesem Projekt vorkommt:
Ueberschriften, Absaetze, Aufzaehlungen, nummerierte Listen, Checkboxen,
Tabellen, Trennlinien, Codebloecke sowie **fett**, *kursiv* und `Code`.
"""

import html
import os
import re
import shutil
import subprocess
import sys
import tempfile

BROWSER_KANDIDATEN = [
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
]

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }

html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }

body {
  font-family: -apple-system, "Helvetica Neue", Helvetica, Arial, sans-serif;
  font-size: 10.2pt;
  line-height: 1.5;
  color: #15181c;
  margin: 0;
  hyphens: auto;
  -webkit-hyphens: auto;
}

h1 {
  font-size: 20pt; line-height: 1.22; font-weight: 700;
  margin: 0 0 4mm 0; letter-spacing: -0.015em;
}
h2 {
  font-size: 13.5pt; line-height: 1.25; font-weight: 700;
  margin: 9mm 0 3mm 0; padding-bottom: 1.6mm;
  border-bottom: 0.6pt solid #c8ccd2;
  break-after: avoid; page-break-after: avoid;
  break-inside: avoid;
}
h3 {
  font-size: 11.2pt; line-height: 1.3; font-weight: 700;
  margin: 6mm 0 2mm 0; color: #22262c;
  break-after: avoid; page-break-after: avoid;
  break-inside: avoid;
}
h1 + p { margin-top: 0; }

p { margin: 0 0 2.6mm 0; orphans: 2; widows: 2; }

strong { font-weight: 700; color: #000; }
em { font-style: italic; }

code {
  font-family: Menlo, "SF Mono", Monaco, Consolas, monospace;
  font-size: 0.86em;
  background: #f1f3f5;
  border: 0.4pt solid #dfe3e8;
  border-radius: 2pt;
  padding: 0.15mm 0.5mm;
  font-variant-ligatures: none;
  overflow-wrap: break-word;
  hyphens: none; -webkit-hyphens: none;
}

pre {
  font-family: Menlo, "SF Mono", Monaco, Consolas, monospace;
  font-size: 7.6pt;
  line-height: 1.38;
  background: #f6f7f9;
  border: 0.5pt solid #dfe3e8;
  border-radius: 2pt;
  padding: 2.5mm 3mm;
  margin: 0 0 3mm 0;
  white-space: pre;
  overflow-wrap: normal;
  font-variant-ligatures: none;
  break-inside: avoid; page-break-inside: avoid;
}
pre code { background: none; border: none; padding: 0; font-size: 1em; }

ul, ol { margin: 0 0 3mm 0; padding-left: 6.5mm; }
li { margin: 0 0 1.5mm 0; break-inside: avoid; page-break-inside: avoid; }
li > p { margin: 0; }

ul.aufgaben { list-style: none; padding-left: 0; }
ul.aufgaben > li { padding-left: 6.5mm; text-indent: -6.5mm; }
ul.aufgaben > li::before {
  content: "\\2610";
  font-size: 1.05em;
  color: #5b6472;
  padding-right: 2mm;
}
ul.aufgaben > li.erledigt::before { content: "\\2611"; color: #2d7a3e; }

table {
  width: 100%;
  border-collapse: collapse;
  margin: 0 0 3.5mm 0;
  font-size: 9.1pt;
  line-height: 1.4;
}
th, td {
  border: 0.5pt solid #ccd1d8;
  padding: 1.5mm 2mm;
  text-align: left;
  vertical-align: top;
  overflow-wrap: break-word;
}
th { background: #eef0f3; font-weight: 700; }
tr { break-inside: avoid; page-break-inside: avoid; }
thead { display: table-header-group; }

a {
  color: inherit;
  text-decoration: underline;
  text-decoration-color: #b4bac2;
  text-underline-offset: 1.5pt;
}

hr {
  border: none;
  border-top: 0.5pt solid #dfe3e8;
  margin: 6mm 0;
}
"""


def inline(text):
    """**fett**, *kursiv* und `Code` in HTML uebersetzen."""
    platzhalter = []

    def code_merken(m):
        platzhalter.append(html.escape(m.group(1), quote=False))
        return "\x00%d\x00" % (len(platzhalter) - 1)

    text = re.sub(r"`([^`]+)`", code_merken, text)
    text = html.escape(text, quote=False)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: '<a href="%s">%s</a>' % (html.escape(m.group(2), quote=True), m.group(1)),
        text,
    )
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text, flags=re.S)
    text = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    return re.sub(
        r"\x00(\d+)\x00", lambda m: "<code>%s</code>" % platzhalter[int(m.group(1))], text
    )


def tabelle(zeilen):
    def zellen(zeile):
        return [z.strip() for z in zeile.strip().strip("|").split("|")]

    kopf = zellen(zeilen[0])
    rumpf = [zellen(z) for z in zeilen[2:]]
    teile = ["<table>", "<thead><tr>"]
    teile += ["<th>%s</th>" % inline(z) for z in kopf]
    teile.append("</tr></thead><tbody>")
    for reihe in rumpf:
        reihe += [""] * (len(kopf) - len(reihe))
        teile.append(
            "<tr>%s</tr>" % "".join("<td>%s</td>" % inline(z) for z in reihe[: len(kopf)])
        )
    teile.append("</tbody></table>")
    return "".join(teile)


def nach_html(md):
    aus = []
    zeilen = md.replace("\r\n", "\n").split("\n")
    i = 0
    n = len(zeilen)

    while i < n:
        zeile = zeilen[i]

        # Codeblock
        if zeile.startswith("```"):
            i += 1
            puffer = []
            while i < n and not zeilen[i].startswith("```"):
                puffer.append(zeilen[i])
                i += 1
            i += 1
            aus.append("<pre><code>%s</code></pre>" % html.escape("\n".join(puffer), quote=False))
            continue

        # Leerzeile
        if not zeile.strip():
            i += 1
            continue

        # Trennlinie
        if re.fullmatch(r"-{3,}", zeile.strip()):
            aus.append("<hr>")
            i += 1
            continue

        # Ueberschrift
        m = re.match(r"(#{1,6})\s+(.*)", zeile)
        if m:
            stufe = len(m.group(1))
            aus.append("<h%d>%s</h%d>" % (stufe, inline(m.group(2).strip()), stufe))
            i += 1
            continue

        # Tabelle
        if zeile.lstrip().startswith("|"):
            puffer = []
            while i < n and zeilen[i].lstrip().startswith("|"):
                puffer.append(zeilen[i])
                i += 1
            if len(puffer) >= 2 and re.fullmatch(r"[\s|:-]+", puffer[1]):
                aus.append(tabelle(puffer))
            else:
                aus.append("<p>%s</p>" % inline(" ".join(z.strip() for z in puffer)))
            continue

        # Listen (Aufzaehlung, Checkboxen, nummeriert)
        m_auf = re.match(r"\s*-\s+\[([ xX])\]\s+(.*)", zeile)
        m_ul = re.match(r"\s*[-*]\s+(.*)", zeile)
        m_ol = re.match(r"\s*(\d+)\.\s+(.*)", zeile)

        if m_auf or m_ul or m_ol:
            if m_auf:
                art, klasse = "ul", ' class="aufgaben"'
            elif m_ul:
                art, klasse = "ul", ""
            else:
                art, klasse = "ol", ""
                start = int(m_ol.group(1))
                if start != 1:
                    klasse = ' start="%d"' % start

            posten = []
            while i < n:
                z = zeilen[i]
                if not z.strip():
                    # Leerzeile beendet die Liste nur, wenn danach kein Posten folgt
                    if i + 1 < n and re.match(r"\s*(-\s+\[[ xX]\]|[-*]\s|\d+\.\s)", zeilen[i + 1]):
                        i += 1
                        continue
                    break
                t_auf = re.match(r"\s*-\s+\[([ xX])\]\s+(.*)", z)
                t_ul = re.match(r"\s*[-*]\s+(.*)", z)
                t_ol = re.match(r"\s*(\d+)\.\s+(.*)", z)
                if t_auf and art == "ul":
                    posten.append([t_auf.group(2), t_auf.group(1).lower() == "x"])
                elif t_ul and art == "ul" and not t_auf:
                    posten.append([t_ul.group(1), None])
                elif t_ol and art == "ol":
                    posten.append([t_ol.group(2), None])
                elif posten and (z.startswith(" ") or z.startswith("\t")):
                    posten[-1][0] += " " + z.strip()  # Fortsetzungszeile
                else:
                    break
                i += 1

            teile = ["<%s%s>" % (art, klasse)]
            for text, erledigt in posten:
                css = ' class="erledigt"' if erledigt else ""
                teile.append("<li%s>%s</li>" % (css, inline(text)))
            teile.append("</%s>" % art)
            aus.append("".join(teile))
            continue

        # Absatz
        puffer = []
        while i < n and zeilen[i].strip():
            z = zeilen[i]
            if (
                z.startswith("#")
                or z.lstrip().startswith("|")
                or z.startswith("```")
                or re.fullmatch(r"-{3,}", z.strip())
                or re.match(r"\s*(-\s+\[[ xX]\]|[-*]\s|\d+\.\s)", z)
            ):
                break
            puffer.append(z.strip())
            i += 1
        if puffer:
            aus.append("<p>%s</p>" % inline(" ".join(puffer)))

    return "\n".join(aus)


def browser_finden():
    # Eigener Pfad hat Vorrang, z. B. ein Playwright-Chromium:
    #   PDF_BROWSER=/pfad/zu/chromium python3 Werkzeuge/pdf_bauen.py ...
    eigen = os.environ.get("PDF_BROWSER")
    if eigen and os.access(eigen, os.X_OK):
        return eigen
    for pfad in BROWSER_KANDIDATEN:
        if os.access(pfad, os.X_OK):
            return pfad
    for name in ("microsoft-edge", "google-chrome", "chromium"):
        pfad = shutil.which(name)
        if pfad:
            return pfad
    return None


def main():
    if len(sys.argv) < 2:
        sys.exit("Aufruf: python3 Werkzeuge/pdf_bauen.py <Datei.md> [Ausgabe.pdf]")

    md_pfad = os.path.abspath(sys.argv[1])
    if not os.path.isfile(md_pfad):
        sys.exit("Nicht gefunden: %s" % md_pfad)
    pdf_pfad = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.splitext(md_pfad)[0] + ".pdf"

    browser = browser_finden()
    if not browser:
        sys.exit("Kein Chromium-Browser gefunden (Edge, Chrome, Chromium oder Brave). "
                 "Eigenen Pfad mit PDF_BROWSER=/pfad/zum/browser angeben.")

    with open(md_pfad, encoding="utf-8") as f:
        md = f.read()

    titel = next((z[2:].strip() for z in md.split("\n") if z.startswith("# ")), os.path.basename(md_pfad))
    dokument = (
        '<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">'
        "<title>%s</title><style>%s</style></head><body>%s</body></html>"
        % (html.escape(titel), CSS, nach_html(md))
    )

    arbeitsordner = tempfile.mkdtemp(prefix="pdf_bauen_")
    html_pfad = os.path.join(arbeitsordner, "dokument.html")
    with open(html_pfad, "w", encoding="utf-8") as f:
        f.write(dokument)

    ergebnis = subprocess.run(
        [
            browser,
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            "--no-first-run",
            "--user-data-dir=" + os.path.join(arbeitsordner, "profil"),
            "--print-to-pdf=" + pdf_pfad,
            "file://" + html_pfad,
        ],
        capture_output=True,
        text=True,
    )

    if not os.path.isfile(pdf_pfad):
        sys.stderr.write(ergebnis.stderr or ergebnis.stdout)
        sys.exit("PDF wurde nicht erzeugt.")

    shutil.rmtree(arbeitsordner, ignore_errors=True)
    print("PDF erzeugt: %s (%.0f KB)" % (pdf_pfad, os.path.getsize(pdf_pfad) / 1024))


if __name__ == "__main__":
    main()
