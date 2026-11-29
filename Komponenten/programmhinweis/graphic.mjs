/**
 * Wahlen 2027 – Programmhinweis
 * OGraf-Grafik nach EBU OGraf v1 (https://ograf.ebu.io/v1/specification/docs/Specification.html)
 *
 * Aufbau (Referenz: SRF Wahlen 2023, unten links, ab Bildrand), bis zu drei Zeilen:
 *   [ 13:20 ][ Erste Stimmen aus dem Bundeshaus ]
 *   [ 16:00 ][ Erste Nationale Hochrechnung ]
 *   Zeit weiss auf Rot (feste Breite), Titel dunkel auf Hellgrau (Breite nach Text).
 *
 * Schritte: Mit «schrittweise» (Standard) zeigt jeder playAction die nächste Zeile; ist die letzte Zeile
 *   zu sehen, blendet der nächste playAction alles aus (currentStep undefined). Ohne «schrittweise» kommen
 *   alle Zeilen mit einem playAction (kurz versetzt). stopAction blendet aus. updateAction tauscht Texte
 *   auch auf Sendung.
 *
 * Einblendung einer Zeile (aus der Referenz Bild für Bild gemessen, 60 fps, 1920x1080):
 *   weisse Kontur um das Zeitfeld: rechte Kante von unten (0–40 ms), Unterkante von rechts (20–90 ms),
 *   Oberkante von links (40–110 ms); rotes Feld blendet ein (90–190 ms), Zeit (120–220 ms), Kontur weg
 *   (150–220 ms); graues Feld wischt von links ein (170–470 ms, bremst ab), Titel blendet ein (200–300 ms).
 * Aus (≈180 ms): Zeilen blenden von unten nach oben aus.
 */

const W = 1920
const H = 1080

// Layout in Pixeln bei 1920x1080 (gemessen)
const L = {
  oben: 869,          // Oberkante der ersten Zeile
  zeileH: 50,
  abstand: 61,        // Zeilenabstand (Oberkante zu Oberkante)
  zeitB: 210,         // Breite rotes Zeitfeld ab Bildrand
  zeitRechts: 22,     // Zeit rechtsbündig, Abstand zum Rand des roten Felds
  textLinks: 23,
  textRechts: 20,
  size: 40,          // Titel
  zeitSize: 38,      // Zeit (Ziffern gleich breit)
  versatz: 0,         // Feinkorrektur Grundlinie
  maxBreite: 1700,    // längere Titel werden schmaler gesetzt
  kontur: 2,
  maxZeilen: 3
}

const FARBE = {
  zeit: '#a80a18',
  zeitText: '#ffffff',
  titel: '#e0e0e0',
  titelText: '#212121',
  kontur: '#ffffff'
}

const DEFAULTS = Object.freeze({
  zeit1: '', titel1: '', zeit2: '', titel2: '', zeit3: '', titel3: '',
  schrittweise: true,
  farbe: FARBE.zeit
})

const FONT_FAMILY = 'Wahlen Text'
const FONT_FALLBACK = '"SRG SSR Type Text", "SRG SSR Type", "Helvetica Neue", Arial, sans-serif'

const CSS = `
  :host { display: block; position: relative; width: 100%; height: 100%; overflow: hidden; pointer-events: none; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  .stage { position: absolute; left: 0; top: 0; width: ${W}px; height: ${H}px; transform-origin: 0 0; overflow: hidden;
           font-family: "${FONT_FAMILY}", ${FONT_FALLBACK}; -webkit-font-smoothing: antialiased; font-weight: 400;
           font-variant-numeric: tabular-nums; }
  .zeile { position: absolute; left: 0; height: ${L.zeileH}px; width: ${W}px; visibility: hidden; }
  .zeit { position: absolute; left: 0; top: 0; width: ${L.zeitB}px; height: 100%; }
  .zeit .flaeche { position: absolute; inset: 0; background: ${FARBE.zeit}; }
  .zeit .txt { position: absolute; right: ${L.zeitRechts}px; top: ${L.versatz}px; color: ${FARBE.zeitText};
               font-size: ${L.zeitSize}px; line-height: ${L.zeileH}px; white-space: nowrap; }
  .titel { position: absolute; left: ${L.zeitB}px; top: 0; height: 100%; overflow: hidden; white-space: nowrap;
           background: ${FARBE.titel}; padding: 0 ${L.textRechts}px 0 ${L.textLinks}px; }
  .titel .txt { position: relative; top: ${L.versatz}px; display: inline-block; color: ${FARBE.titelText};
                font-size: ${L.size}px; line-height: ${L.zeileH}px; }
  .linie { position: absolute; background: ${FARBE.kontur}; opacity: 0; }
  .l-rechts { right: 0; top: 0; width: ${L.kontur}px; height: 100%; transform-origin: 50% 100%; }
  .l-unten { left: 0; bottom: 0; height: ${L.kontur}px; width: 100%; transform-origin: 100% 50%; }
  .l-oben { left: 0; top: 0; height: ${L.kontur}px; width: 100%; transform-origin: 0% 50%; }
`

class Programmhinweis extends HTMLElement {
  constructor () {
    super()
    this._data = { ...DEFAULTS }
    this._step = undefined
    this._gezeigt = 0             // Anzahl sichtbarer Zeilen
    this._laufend = new Set()
    this._warteschlange = Promise.resolve()
    this._resizeObserver = null
  }

  // ---------------- OGraf: Pflichtmethoden ----------------

  async load (params) {
    this._data = this._normalisieren({ ...DEFAULTS, ...(params?.data || {}) })
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' })
    const zeile = i => `<div class="zeile" style="top:${L.oben + i * L.abstand}px">
        <div class="zeit"><div class="flaeche"></div><span class="txt"></span>
          <i class="linie l-rechts"></i><i class="linie l-unten"></i><i class="linie l-oben"></i></div>
        <div class="titel"><span class="txt"></span></div>
      </div>`
    this.shadowRoot.innerHTML = `<style>${CSS}</style>
      <div class="stage">${[0, 1, 2].map(zeile).join('')}</div>`
    this._stage = this.shadowRoot.querySelector('.stage')
    this._zeilen = [...this.shadowRoot.querySelectorAll('.zeile')].map(z => ({
      el: z,
      zeit: z.querySelector('.zeit'),
      zeitFlaeche: z.querySelector('.zeit .flaeche'),
      zeitText: z.querySelector('.zeit .txt'),
      titel: z.querySelector('.titel'),
      titelText: z.querySelector('.titel .txt'),
      linien: [z.querySelector('.l-rechts'), z.querySelector('.l-unten'), z.querySelector('.l-oben')]
    }))
    this._skalieren()
    this._resizeObserver = new ResizeObserver(() => this._skalieren())
    this._resizeObserver.observe(this)
    await this._schriftenLaden()
    this._zeilen.forEach((z, i) => this._textSetzen(i))
    return { statusCode: 200, statusMessage: 'Geladen' }
  }

  async dispose () {
    this._alleAnimationenBeenden()
    if (this._resizeObserver) this._resizeObserver.disconnect()
    if (this.shadowRoot) this.shadowRoot.innerHTML = ''
    return { statusCode: 200, statusMessage: 'Entladen' }
  }

  playAction (params = {}) {
    return this._einreihen(async () => {
      const skip = !!params.skipAnimation
      const n = this._anzahl()
      const schritte = this._data.schrittweise ? n : Math.min(n, 1)
      const ziel = (Number.isInteger(params.goto) && params.goto >= 0)
        ? params.goto
        : (this._step ?? -1) + (Number.isInteger(params.delta) ? params.delta : 1)
      if (n === 0 || ziel >= schritte || ziel < 0) {
        await this._aus(skip)
        return { statusCode: 200, statusMessage: 'Ausgeblendet', currentStep: undefined }
      }
      const soll = this._data.schrittweise ? ziel + 1 : n
      if (soll < this._gezeigt) await this._zeilenAus(soll, skip)
      else await this._zeilenEin(this._gezeigt, soll, skip)
      this._step = ziel
      return { statusCode: 200, statusMessage: `Zeile ${soll} von ${n}`, currentStep: ziel }
    })
  }

  stopAction (params = {}) {
    return this._einreihen(async () => {
      await this._aus(!!params.skipAnimation)
      return { statusCode: 200, statusMessage: 'Ausgeblendet' }
    })
  }

  updateAction (params = {}) {
    return this._einreihen(async () => {
      const skip = !!params.skipAnimation
      const alt = this._data
      const neu = this._normalisieren({ ...alt, ...(params.data || {}) })
      this._data = neu
      if (this._gezeigt === 0) {
        this._zeilen.forEach((z, i) => this._textSetzen(i))
        return { statusCode: 200, statusMessage: 'Aktualisiert' }
      }
      const n = this._anzahl()
      if (n === 0) { await this._aus(skip); return { statusCode: 200, statusMessage: 'Leer, ausgeblendet' } }
      // Sichtbare Zeilen: geänderte Texte tauschen; weggefallene Zeilen ausblenden
      const bleiben = Math.min(this._gezeigt, n)
      const wechsel = []
      for (let i = 0; i < bleiben; i++) {
        if (alt[`zeit${i + 1}`] !== neu[`zeit${i + 1}`] || alt[`titel${i + 1}`] !== neu[`titel${i + 1}`] || alt.farbe !== neu.farbe) {
          wechsel.push(this._wechseln(i, skip))
        }
      }
      await Promise.all(wechsel)
      if (bleiben < this._gezeigt) await this._zeilenAus(bleiben, skip)
      // Ohne «schrittweise» kommen neue Zeilen gleich dazu
      if (!neu.schrittweise && n > this._gezeigt) await this._zeilenEin(this._gezeigt, n, skip)
      this._step = neu.schrittweise ? this._gezeigt - 1 : 0
      for (let i = this._gezeigt; i < L.maxZeilen; i++) this._textSetzen(i)
      return { statusCode: 200, statusMessage: 'Aktualisiert', currentStep: this._step }
    })
  }

  customAction (params = {}) {
    return Promise.resolve({ statusCode: 400, statusMessage: `Unbekannte customAction: ${params.id}` })
  }

  // ---------------- Aufbau ----------------

  _normalisieren (d) {
    const n = { ...d }
    const eintraege = []
    for (let i = 1; i <= L.maxZeilen; i++) {
      const zeit = String(n[`zeit${i}`] ?? '').trim()
      const titel = String(n[`titel${i}`] ?? '').trim()
      if (titel) eintraege.push({ zeit, titel })
    }
    // Leere Zeilen werden übersprungen: die gefüllten rücken nach oben
    for (let i = 1; i <= L.maxZeilen; i++) {
      n[`zeit${i}`] = eintraege[i - 1]?.zeit ?? ''
      n[`titel${i}`] = eintraege[i - 1]?.titel ?? ''
    }
    n.schrittweise = n.schrittweise !== false && n.schrittweise !== 'false'
    n.farbe = /^#[0-9a-fA-F]{6}$/.test(n.farbe || '') ? n.farbe.toLowerCase() : FARBE.zeit
    return n
  }

  _anzahl () {
    let n = 0
    for (let i = 1; i <= L.maxZeilen; i++) if (this._data[`titel${i}`]) n = i
    return n
  }

  _skalieren () {
    if (!this._stage) return
    const r = this.getBoundingClientRect()
    const w = r.width || W
    const h = r.height || H
    const s = Math.min(w / W, h / H)
    this._stage.style.transform = `translate(${(w - W * s) / 2}px, ${(h - H * s) / 2}px) scale(${s})`
  }

  async _schriftenLaden () {
    // Schriften optional aus fonts/fonts.json. Fehlende Dateien werden übersprungen (Rückfall: Systemschrift).
    try {
      const basis = new URL('./fonts/', import.meta.url)
      const r = await fetch(new URL('fonts.json', basis))
      if (!r.ok) return
      const liste = await r.json()
      await Promise.all((liste.schriften || []).map(async f => {
        try {
          const face = new FontFace(FONT_FAMILY, `url("${new URL(f.datei, basis)}")`, { weight: String(f.gewicht || 400), style: f.stil || 'normal' })
          await Promise.race([face.load(), new Promise((_, rej) => setTimeout(() => rej(new Error('Zeit')), 3000))])
          document.fonts.add(face)
        } catch (e) { /* Datei fehlt oder ungültig: Rückfallschrift */ }
      }))
    } catch (e) { /* keine fonts.json */ }
  }

  _textSetzen (i) {
    const z = this._zeilen[i]
    z.zeitText.textContent = this._data[`zeit${i + 1}`]
    z.titelText.textContent = this._data[`titel${i + 1}`]
    z.zeitFlaeche.style.background = this._data.farbe
    // Zu lange Titel schmaler setzen
    z.titelText.style.fontSize = `${L.size}px`
    let s = L.size
    while (z.titel.offsetWidth > L.maxBreite && s > L.size * 0.6) {
      s -= 1
      z.titelText.style.fontSize = `${s}px`
    }
  }

  // ---------------- Animationen ----------------

  _anim (el, keyframes, optionen, skip) {
    const a = el.animate(keyframes, { fill: 'forwards', ...optionen, ...(skip ? { duration: 0, delay: 0 } : {}) })
    this._laufend.add(a)
    return a.finished.then(() => {
      try { a.commitStyles() } catch (e) { /* Element nicht mehr im DOM */ }
      a.cancel()
    }).catch(() => {}).finally(() => this._laufend.delete(a))
  }

  _alleAnimationenBeenden () {
    for (const a of [...this._laufend]) { try { a.finish() } catch (e) { /* bereits beendet */ } }
  }

  _einreihen (fn) {
    const p = this._warteschlange.then(fn, fn)
    this._warteschlange = p.catch(() => {})
    return p.catch(e => ({ statusCode: 500, statusMessage: String(e && e.message ? e.message : e) }))
  }

  // Zeilen von (einschliesslich) bis (ausschliesslich) einblenden, kurz versetzt
  async _zeilenEin (von, bis, skip) {
    const laeufe = []
    for (let i = von; i < bis; i++) laeufe.push(this._zeileEin(i, (i - von) * 150, skip))
    this._gezeigt = Math.max(this._gezeigt, bis)
    await Promise.all(laeufe)
  }

  _zeileEin (i, start, skip) {
    const z = this._zeilen[i]
    this._textSetzen(i)
    z.el.style.opacity = '1'
    z.zeitFlaeche.style.opacity = '0'
    z.zeitText.style.opacity = '0'
    z.titelText.style.opacity = '0'
    z.titel.style.clipPath = 'inset(0 100% 0 0)'
    const [rechts, unten, oben] = z.linien
    rechts.style.transform = 'scaleY(0)'
    unten.style.transform = 'scaleX(0)'
    oben.style.transform = 'scaleX(0)'
    z.linien.forEach(l => { l.style.opacity = '1' })
    z.el.style.visibility = 'visible'
    const t = ms => start + ms
    return Promise.all([
      this._anim(rechts, [{ transform: 'scaleY(0)' }, { transform: 'scaleY(1)' }], { duration: 40, delay: t(0), easing: 'linear' }, skip),
      this._anim(unten, [{ transform: 'scaleX(0)' }, { transform: 'scaleX(1)' }], { duration: 70, delay: t(20), easing: 'ease-out' }, skip),
      this._anim(oben, [{ transform: 'scaleX(0)' }, { transform: 'scaleX(1)' }], { duration: 70, delay: t(40), easing: 'ease-in-out' }, skip),
      this._anim(z.zeitFlaeche, [{ opacity: 0 }, { opacity: 1 }], { duration: 100, delay: t(90), easing: 'linear' }, skip),
      this._anim(z.zeitText, [{ opacity: 0 }, { opacity: 1 }], { duration: 100, delay: t(120), easing: 'linear' }, skip),
      ...z.linien.map(l => this._anim(l, [{ opacity: 1 }, { opacity: 0 }], { duration: 70, delay: t(150), easing: 'linear' }, skip)),
      this._anim(z.titel, [{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)' }],
        { duration: 300, delay: t(170), easing: 'cubic-bezier(0.2, 0.7, 0.3, 1)' }, skip),
      this._anim(z.titelText, [{ opacity: 0 }, { opacity: 1 }], { duration: 100, delay: t(200), easing: 'linear' }, skip)
    ])
  }

  // Zeilen ab «ab» ausblenden (von unten nach oben)
  async _zeilenAus (ab, skip) {
    const laeufe = []
    for (let i = this._gezeigt - 1, k = 0; i >= ab; i--, k++) {
      const z = this._zeilen[i]
      laeufe.push(this._anim(z.el, [{ opacity: 1 }, { opacity: 0 }], { duration: 100, delay: k * 40, easing: 'linear' }, skip)
        .then(() => { z.el.style.visibility = 'hidden' }))
    }
    await Promise.all(laeufe)
    this._gezeigt = Math.min(this._gezeigt, ab)
  }

  async _aus (skip) {
    if (this._gezeigt > 0) await this._zeilenAus(0, skip)
    this._step = undefined
  }

  // Auf Sendung neuer Text in einer Zeile: Texte blenden aus, graues Feld passt die Breite an, Texte blenden ein
  async _wechseln (i, skip) {
    const z = this._zeilen[i]
    const vorher = z.titel.offsetWidth
    await Promise.all([
      this._anim(z.zeitText, [{ opacity: 1 }, { opacity: 0 }], { duration: 100, easing: 'linear' }, skip),
      this._anim(z.titelText, [{ opacity: 1 }, { opacity: 0 }], { duration: 100, easing: 'linear' }, skip)
    ])
    this._textSetzen(i)
    const nachher = z.titel.offsetWidth
    await Promise.all([
      this._anim(z.titel, [{ width: `${vorher}px` }, { width: `${nachher}px` }],
        { duration: 220, easing: 'cubic-bezier(0.65, 0, 0.35, 1)' }, skip).then(() => { z.titel.style.width = '' }),
      this._anim(z.zeitText, [{ opacity: 0 }, { opacity: 1 }], { duration: 150, delay: 200, easing: 'linear' }, skip),
      this._anim(z.titelText, [{ opacity: 0 }, { opacity: 1 }], { duration: 150, delay: 200, easing: 'linear' }, skip)
    ])
  }
}

export default Programmhinweis
