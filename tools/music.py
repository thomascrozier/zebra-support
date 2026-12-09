"""Dessins des leçons du site : portées, clavier, cartes de rythme, en SVG.

Les signes musicaux viennent de la police Bravura (SIL Open Font License,
celle de l'app), extraits en tracés dans tools/glyphs.json : le site ne
charge aucune police. Unités de Bravura : 1000 par cadratin = 4 interlignes.

Dans le contenu, un dessin s'insère par [[fig:nom]] ; build.py remplace la
marque par figure(nom, langue).
"""
import html
import json
import os

G = json.load(open(os.path.join(os.path.dirname(__file__), "glyphs.json")))

INK = "#2A1E14"
LINE = "#5B4A3B"
ACCENT = "#E85400"
SOFT = "#FFE3CC"

GAP = 12  # interligne, en pixels SVG

NAMES = {
    "en": ["C", "D", "E", "F", "G", "A", "B"],
    "fr": ["do", "ré", "mi", "fa", "sol", "la", "si"],
    "de": ["C", "D", "E", "F", "G", "A", "H"],
    "es": ["do", "re", "mi", "fa", "sol", "la", "si"],
    "it": ["do", "re", "mi", "fa", "sol", "la", "si"],
}
SHARPS = {
    "en": ["F♯", "C♯", "G♯", "D♯", "A♯", "E♯", "B♯"],
    "fr": ["fa♯", "do♯", "sol♯", "ré♯", "la♯", "mi♯", "si♯"],
    "de": ["Fis", "Cis", "Gis", "Dis", "Ais", "Eis", "His"],
    "es": ["fa♯", "do♯", "sol♯", "re♯", "la♯", "mi♯", "si♯"],
    "it": ["fa♯", "do♯", "sol♯", "re♯", "la♯", "mi♯", "si♯"],
}
FLATS = {
    "en": ["B♭", "E♭", "A♭", "D♭", "G♭", "C♭", "F♭"],
    "fr": ["si♭", "mi♭", "la♭", "ré♭", "sol♭", "do♭", "fa♭"],
    "de": ["B", "Es", "As", "Des", "Ges", "Ces", "Fes"],
    "es": ["si♭", "mi♭", "la♭", "re♭", "sol♭", "do♭", "fa♭"],
    "it": ["si♭", "mi♭", "la♭", "re♭", "sol♭", "do♭", "fa♭"],
}

# Légendes des dessins, par langue.
T = {
    "en": {"minor_forms": ["Natural minor", "Harmonic minor", "Melodic minor (going up)"], "inversions": ["Root position", "First inversion", "Second inversion"], "grand_cap": "Right hand in treble clef, left hand in bass clef", "pause": "Pause", "listen": "Listen", "rests": ["Whole rest","Half rest","Quarter rest","Eighth rest","Sixteenth rest"], "lines": "Lines", "spaces": "Spaces", "middle_c": "middle C", "treble": "Treble clef",
           "bass": "Bass clef", "whole": "W", "half": "H", "steps_legend": "W = whole step, H = half step",
           "major": "Major", "minor": "Minor", "same_place": "Same place, two names",
           "intervals": ["2nd", "3rd", "4th", "5th", "octave"],
           "figures": [("Whole note (semibreve)", "4"), ("Half note (minim)", "2"), ("Quarter note (crotchet)", "1"), ("Eighth note (quaver)", "½"), ("Sixteenth note (semiquaver)", "¼")],
           "beats": "beats", "beat": "beat", "rest": "rest"},
    "fr": {"minor_forms": ["Mineure naturelle", "Mineure harmonique", "Mineure mélodique (en montant)"], "inversions": ["État fondamental", "1er renversement", "2e renversement"], "grand_cap": "Main droite en clé de sol, main gauche en clé de fa", "pause": "Pause", "listen": "Écouter", "rests": ["pause","demi-pause","soupir","demi-soupir","quart de soupir"], "lines": "Sur les lignes", "spaces": "Dans les interlignes", "middle_c": "do du milieu", "treble": "Clé de sol",
           "bass": "Clé de fa", "whole": "T", "half": "½", "steps_legend": "T = ton, ½ = demi-ton",
           "major": "Majeur", "minor": "Mineur", "same_place": "Même place, deux noms",
           "intervals": ["seconde", "tierce", "quarte", "quinte", "octave"],
           "figures": [("Ronde", "4"), ("Blanche", "2"), ("Noire", "1"), ("Croche", "½"), ("Double croche", "¼")],
           "beats": "temps", "beat": "temps", "rest": "silence"},
    "de": {"minor_forms": ["Natürliches Moll", "Harmonisches Moll", "Melodisches Moll (aufwärts)"], "inversions": ["Grundstellung", "Sextakkord", "Quartsextakkord"], "grand_cap": "Rechte Hand im Violinschlüssel, linke Hand im Bassschlüssel", "pause": "Pause", "listen": "Anhören", "rests": ["Ganze Pause","Halbe Pause","Viertelpause","Achtelpause","Sechzehntelpause"], "lines": "Auf den Linien", "spaces": "In den Zwischenräumen", "middle_c": "mittleres C", "treble": "Violinschlüssel",
           "bass": "Bassschlüssel", "whole": "G", "half": "H", "steps_legend": "G = Ganzton, H = Halbton",
           "major": "Dur", "minor": "Moll", "same_place": "Gleiche Stelle, zwei Namen",
           "intervals": ["Sekunde", "Terz", "Quarte", "Quinte", "Oktave"],
           "figures": [("Ganze", "4"), ("Halbe", "2"), ("Viertel", "1"), ("Achtel", "½"), ("Sechzehntel", "¼")],
           "beats": "Schläge", "beat": "Schlag", "rest": "Pause"},
    "es": {"minor_forms": ["Menor natural", "Menor armónica", "Menor melódica (subiendo)"], "inversions": ["Estado fundamental", "Primera inversión", "Segunda inversión"], "grand_cap": "Mano derecha en clave de sol, mano izquierda en clave de fa", "pause": "Pausa", "listen": "Escuchar", "rests": ["silencio de redonda","silencio de blanca","silencio de negra","silencio de corchea","silencio de semicorchea"], "lines": "En las líneas", "spaces": "En los espacios", "middle_c": "do central", "treble": "Clave de sol",
           "bass": "Clave de fa", "whole": "T", "half": "S", "steps_legend": "T = tono, S = semitono",
           "major": "Mayor", "minor": "Menor", "same_place": "Mismo lugar, dos nombres",
           "intervals": ["segunda", "tercera", "cuarta", "quinta", "octava"],
           "figures": [("Redonda", "4"), ("Blanca", "2"), ("Negra", "1"), ("Corchea", "½"), ("Semicorchea", "¼")],
           "beats": "tiempos", "beat": "tiempo", "rest": "silencio"},
    "it": {"minor_forms": ["Minore naturale", "Minore armonica", "Minore melodica (salendo)"], "inversions": ["Stato fondamentale", "Primo rivolto", "Secondo rivolto"], "grand_cap": "Mano destra in chiave di violino, mano sinistra in chiave di basso", "pause": "Pausa", "listen": "Ascolta", "rests": ["pausa di semibreve","pausa di minima","pausa di semiminima","pausa di croma","pausa di semicroma"], "lines": "Sui righi", "spaces": "Negli spazi", "middle_c": "do centrale", "treble": "Chiave di violino",
           "bass": "Chiave di basso", "whole": "T", "half": "S", "steps_legend": "T = tono, S = semitono",
           "major": "Maggiore", "minor": "Minore", "same_place": "Stesso posto, due nomi",
           "intervals": ["seconda", "terza", "quarta", "quinta", "ottava"],
           "figures": [("Semibreve", "4"), ("Minima", "2"), ("Semiminima", "1"), ("Croma", "½"), ("Semicroma", "¼")],
           "beats": "movimenti", "beat": "movimento", "rest": "pausa"},
}


def esc(s):
    return html.escape(s, quote=True)


def glyph(name, x, y, size=GAP, fill=INK):
    """Un signe de Bravura, origine (ligne de base) en (x, y). size = interligne."""
    s = size / 250.0
    return '<path d="%s" transform="translate(%.1f %.1f) scale(%.4f %.4f)" fill="%s"/>' % (
        G[name]["d"], x, y, s, -s, fill)


def halo(x, y, m, size=GAP, times=None):
    """Un halo derrière une tête de note (origine du signe en x, y), éteint par
    défaut : assets/audio.js l'allume pendant que la note m sonne. times : les
    seuls temps (en battements) où il s'allume, quand la même note revient."""
    t = ' data-t="%s"' % " ".join("%g" % v for v in times) if times else ""
    return '<ellipse class="halo" data-m="%d"%s cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f"/>' % (
        m, t, x + size * 0.59, y, size * 0.95, size * 0.8)


def seg_svg(svg, i):
    """Marque un dessin comme la partie i de sa figure, encadrée quand elle sonne."""
    return svg.replace("<svg ", '<svg data-seg="%d" ' % i, 1)


def step_of(letter_index, octave):
    """Position diatonique : do4 = 0, ré4 = 1… (une unité = une demi-interligne)."""
    return (octave - 4) * 7 + letter_index


CLEFS = {
    # clé : (pas de la ligne du bas, nom du signe, pas de la ligne d'origine du signe)
    "treble": (2, "gClef", 4),
    "bass": (-10, "fClef", -4),
}


class Staff:
    def __init__(self, clef, width, top=40, timesig=None):
        self.clef = clef
        self.bottom_step, self.clef_glyph, self.clef_step = CLEFS[clef]
        self.top = top
        self.width = width
        self.bottom_y = top + 4 * GAP
        self.parts = []
        for i in range(5):
            y = top + i * GAP
            self.parts.append('<line x1="4" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.2"/>' % (
                y, width - 4, y, LINE))
        self.parts.append(glyph(self.clef_glyph, 10, self.y(self.clef_step)))
        if timesig:
            up, down = timesig
            self.parts.append(glyph("timeSig%d" % up, 48, self.y(self.bottom_step + 6)))
            self.parts.append(glyph("timeSig%d" % down, 48, self.y(self.bottom_step + 2)))

    def y(self, step):
        return self.bottom_y - (step - self.bottom_step) * GAP / 2.0

    def ledgers(self, x, step):
        top_step = self.bottom_step + 8
        out = []
        s = self.bottom_step - 2
        while s >= step:
            out.append(s)
            s -= 2
        s = top_step + 2
        while s <= step:
            out.append(s)
            s += 2
        for ls in out:
            y = self.y(ls)
            self.parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.4"/>' % (
                x - 5, y, x + 20, y, LINE))

    def note(self, x, step, color=INK, glyph_name="noteheadBlack", acc=None):
        self.parts.append(halo(x, self.y(step), midi(step)))
        self.ledgers(x, step)
        if acc:
            self.parts.append(glyph(acc, x - 13, self.y(step), fill=color))
        self.parts.append(glyph(glyph_name, x, self.y(step), fill=color))

    def acc(self, x, step, name, color=INK):
        self.parts.append(glyph(name, x, self.y(step), fill=color))

    def label(self, x, text, color=INK, y=None, bold=False, size=13):
        y = y if y is not None else self.bottom_y + 38
        self.parts.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="%d" fill="%s"%s>%s</text>' % (
            x, y, size, color, ' font-weight="700"' if bold else "", esc(text)))

    def heading(self, text):
        self.parts.append('<text x="%.1f" y="14" text-anchor="middle" font-size="13" font-weight="600" fill="#6B5A4A">%s</text>' % (
            self.width / 2.0, esc(text)))

    def svg(self, height=136, title=""):
        return ('<svg class="staff" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s" '
                'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Helvetica,Arial,sans-serif">%s</svg>') % (
            self.width, height, self.width, height, esc(title), "".join(self.parts))


def fig(svg, caption=""):
    cap = '<figcaption>%s</figcaption>' % esc(caption) if caption else ""
    return '<figure class="lesson-fig">%s%s</figure>' % (svg, cap)


def staff_notes(lang, clef, steps, caption, highlight=None, start=70, spacing=40, labels=True, title="", heading=None):
    highlight = highlight or []
    width = start + spacing * len(steps) + 10
    st = Staff(clef, width)
    if heading:
        st.heading(heading)
    for i, s in enumerate(steps):
        x = start + i * spacing
        color = ACCENT if s in highlight else INK
        st.note(x, s, color=color)
        if labels:
            st.label(x + 4, NAMES[lang][s % 7], color=color, bold=s in highlight)
    return st.svg(title=title or caption)


def keyboard(lang, first_octave=4, octaves=1, highlight=(), marks=None, labels=True, extra_c=True):
    """Clavier : touches blanches de do(first_octave) à do(first_octave+octaves).
    highlight : indices de touches blanches (0 = do) à colorer.
    marks : liste de textes entre touches blanches successives (pour la gamme)."""
    # Le dessin reprend celui de l'app (PianoWhiteKey, PianoBlackKey,
    # KeyboardGeometry) : une blanche quatre fois plus haute que large, en
    # dégradé blanc → gris clair, bord sombre et coins arrondis ; une noire de
    # 0,6 fois la largeur et la hauteur d'une blanche, en dégradé noir, arrondie
    # en bas ; la touche mise en avant en dégradé jaune → orange → rouge. Le
    # clavier est posé dans un boîtier sombre, comme sur l'écran de l'app.
    global _KB_SEQ
    _KB_SEQ += 1
    uid = "kb%d" % _KB_SEQ
    wk, hk, gap, pad = 40, 160, 2, 7
    bw, bh = wk * 0.6, hk * 0.6
    n_white = 7 * octaves + (1 if extra_c else 0)
    top = 28 if marks else 0
    kx, ky = pad, top + pad  # coin des touches dans le boîtier
    width = wk * n_white + 2 * pad
    height = top + hk + 2 * pad
    defs = (
        '<defs>'
        '<linearGradient id="%(u)sw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#E6E6E6"/></linearGradient>'
        '<linearGradient id="%(u)son" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFCC00"/><stop offset=".5" stop-color="#FF9500"/><stop offset="1" stop-color="#FF3B30"/></linearGradient>'
        '<linearGradient id="%(u)sb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000000"/><stop offset="1" stop-color="#262626"/></linearGradient>'
        '<linearGradient id="%(u)sedge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".3"/><stop offset="1" stop-color="#000" stop-opacity=".7"/></linearGradient>'
        '<filter id="%(u)ssh" x="-20%%" y="-10%%" width="140%%" height="130%%"><feDropShadow dx="0" dy="2" stdDeviation="2" flood-color="#000" flood-opacity=".35"/></filter>'
        '<filter id="%(u)sglow" x="-30%%" y="-10%%" width="160%%" height="140%%"><feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="#E85400" flood-opacity=".45"/></filter>'
        '</defs>') % {"u": uid}
    parts = [defs, '<rect x="0" y="%d" width="%d" height="%d" rx="14" fill="#1C1C1E"/>' % (top, width, hk + 2 * pad)]
    for i in range(n_white):
        x = kx + i * wk + gap / 2.0
        on = i in highlight
        m = midi(i) + 12 * (first_octave - 4)  # data-m : la touche s'allume à l'écoute
        parts.append('<rect data-m="%d" x="%.1f" y="%d" width="%.1f" height="%d" rx="7" fill="url(#%s%s)" stroke="%s" '
                     'stroke-width="1.5" filter="url(#%s%s)"/>' % (
                         m, x, ky, wk - gap, hk, uid, "on" if on else "w",
                         "rgba(255,255,255,.45)" if on else "url(#%sedge)" % uid, uid, "glow" if on else "sh"))
        if labels:
            parts.append('<text data-m="%d" x="%.1f" y="%.1f" text-anchor="middle" font-size="13" font-weight="700" fill="%s">%s</text>' % (
                m, kx + i * wk + wk / 2.0, ky + hk * 0.85 + 4, "#fff" if on else "rgba(0,0,0,.7)",
                esc(NAMES[lang][i % 7])))
    r = 5  # arrondi du bas des noires
    for i in range(n_white - 1):
        if i % 7 in (0, 1, 3, 4, 5):
            x = kx + (i + 1) * wk - bw / 2.0
            d = "M%.1f %d h%.1f v%.1f q0 %d -%d %d h-%.1f q-%d 0 -%d -%d z" % (
                x, ky, bw, bh - r, r, r, r, bw - 2 * r, r, r, r)
            parts.append('<path data-m="%d" d="%s" fill="url(#%sb)" stroke="rgba(255,255,255,.18)" stroke-width="1.2" '
                         'filter="url(#%ssh)"/>' % (midi(i) + 1 + 12 * (first_octave - 4), d, uid, uid))
    if marks:
        for i, m in enumerate(marks):
            x = kx + (i + 1) * wk
            parts.append('<text x="%d" y="18" text-anchor="middle" font-size="14" font-weight="700" fill="%s">%s</text>' % (
                x, ACCENT if m in ("½", "H", "S") else INK, esc(m)))
    return ('<svg class="keys" viewBox="0 0 %d %d" width="%d" height="%d" role="img" '
            'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Helvetica,Arial,sans-serif">%s</svg>') % (
        width, height, width, height, "".join(parts))


_KB_SEQ = 0


def rhythm_cards(lang):
    t = T[lang]
    notes = ["noteWhole", "noteHalfUp", "noteQuarterUp", "note8thUp", "note16thUp"]
    rests = ["restWhole", "restHalf", "restQuarter", "rest8th", "rest16th"]
    cards = []
    for (name, dur), n, r, rname in zip(t["figures"], notes, rests, t["rests"]):
        unit = t["beat"] if dur in ("1", "½", "¼") else t["beats"]
        # Une interligne de 14 px ; la ronde et les silences longs se posent sur une ligne.
        svg = ('<svg viewBox="0 0 120 80" width="120" height="80" aria-hidden="true">'
               '<line x1="6" y1="56" x2="114" y2="56" stroke="#d9c7b5" stroke-width="1"/>%s%s%s</svg>') % (
            halo(22, 56, 67, size=14), glyph(n, 22, 56, size=14), glyph(r, 84, 56 if r in ("restWhole", "restHalf") else 42, size=14))
        length = {"4": 4.0, "2": 2.0, "1": 1.0, "½": 0.5, "¼": 0.25}[dur]
        events = [[i * length, [67], length * 0.92] for i in range(int(4 / length))]
        clicks = [[float(b), b == 0] for b in range(4)]
        cards.append('<div class="rcard">%s<strong>%s</strong><span>%s %s</span><span class="rest">%s</span>%s</div>' % (
            svg, esc(name), dur, esc(unit), esc(rname), play_button(lang, events, 72, clicks)))
    return '<div class="rcards">%s</div>' % "".join(cards)


def time_signatures(lang):
    out = []
    for up in (4, 3):
        st = Staff("treble", 90 + 40 * up, timesig=(up, 4))
        first = 0 if up == 4 else 9  # début de la mesure dans program("time_signatures")
        for i in range(up):
            st.parts.append(halo(90 + i * 40, st.y(4), 67, times=[first + i + k * up for k in range(2)]))
            st.parts.append(glyph("noteQuarterUp", 90 + i * 40, st.y(4)))
        st.parts.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.6"/>' % (
            st.width - 6, st.top, st.width - 6, st.bottom_y, LINE))
        out.append(seg_svg(st.svg(height=96, title="%d/4" % up), len(out)))
    return fig('<div class="row">%s</div>' % "".join(out))


def key_signature(lang, kind):
    if kind == "sharps":
        steps, names, g = [10, 7, 11, 8, 5, 9, 6], SHARPS[lang], "accidentalSharp"
    else:
        steps, names, g = [6, 9, 5, 8, 4, 7, 3], FLATS[lang], "accidentalFlat"
    st = Staff("treble", 70 + 7 * 34)
    for i, (s, nm) in enumerate(zip(steps, names)):
        x = 64 + i * 34
        st.acc(x, s, g, color=ACCENT if i == 0 else INK)
        st.label(x + 4, nm, size=12)
    return st.svg(title=" ".join(names))


def chord(lang, steps, title):
    st = Staff("treble", 130)
    for s in steps:
        st.note(70, s)
    st.label(78, title, bold=True)
    st.label(78, " ".join(NAMES[lang][s % 7] for s in steps), y=st.bottom_y + 58, size=12)
    return st.svg(height=160, title=title)


# --- L'écoute ---------------------------------------------------------------
# Chaque dessin peut porter un bouton ▶ : assets/audio.js joue les notes avec
# un petit synthé du navigateur (aucun fichier son). Le programme est une liste
# d'événements [temps en battements, [notes MIDI], durée en battements] et de
# clics de métronome [temps, accent].
SEMI = [0, 2, 4, 5, 7, 9, 11]


def midi(step):
    """Position diatonique (do4 = 0) vers note MIDI (do4 = 60), sans altération."""
    return 60 + 12 * (step // 7) + SEMI[step % 7]


def seq(steps, dur=1.0, gap=0.0, start=0.0):
    """Des notes l'une après l'autre."""
    return [[start + i * (dur + gap), [midi(x)], dur] for i, x in enumerate(steps)]


def play_button(lang, events, bpm=80, clicks=None, segments=None):
    """segments : [début, fin] en battements de chaque partie du dessin
    (data-seg = son rang), encadrée pendant qu'elle sonne."""
    prog = {"bpm": bpm, "ev": events, "clk": clicks or []}
    if segments:
        prog["seg"] = segments
    data = json.dumps(prog, separators=(",", ":"))
    return ('<button class="play" type="button" data-play=\'%s\'>'
            '<svg class="i-play" viewBox="0 0 10 12" width="10" height="12" aria-hidden="true"><path d="M0 0l10 6-10 6z" fill="currentColor"/></svg>'
            '<svg class="i-pause" viewBox="0 0 10 12" width="10" height="12" aria-hidden="true"><path d="M0 0h3.5v12H0zM6.5 0H10v12H6.5z" fill="currentColor"/></svg>'
            '<span class="l-play">%s</span><span class="l-pause">%s</span></button>') % (
        esc(data), esc(T[lang]["listen"]), esc(T[lang]["pause"]))


def program(name):
    """Ce que joue le bouton d'un dessin, ou None."""
    if name == "treble_lines":
        return {"ev": seq([2, 4, 6, 8, 10]) + seq([3, 5, 7, 9], start=6), "seg": [[0, 5], [6, 10]]}
    if name == "treble_landmarks":
        return {"ev": seq([0, 4, 10], dur=1, gap=0.5)}
    if name == "bass_lines":
        return {"ev": seq([-10, -8, -6, -4, -2]) + seq([-9, -7, -5, -3], start=6), "seg": [[0, 5], [6, 10]]}
    if name == "bass_vs_treble":
        # Les deux portées jouent chacune à leur tour : [début, fin, rang de la partie].
        return {"ev": seq([2, -10], dur=1.5, gap=0.5) + seq([3, -9], dur=1.5, gap=0.5, start=5),
                "seg": [[0, 1.5, 0], [2, 3.5, 1], [5, 6.5, 0], [7, 8.5, 1]]}
    if name == "middle_c":
        return {"ev": [[0, [60], 2]]}
    if name == "keyboard_names":
        return {"ev": seq(range(0, 8), dur=0.75)}
    if name == "major_scale":
        return {"ev": seq(range(0, 8), dur=0.75) + [[6.5, [60, 64, 67, 72], 2]]}
    if name == "chords":
        maj, mino = [7, 9, 11], [5, 7, 9]
        return {"ev": seq(maj, dur=0.5) + [[1.75, [midi(x) for x in maj], 2]]
                + seq(mino, dur=0.5, start=4.5) + [[6.25, [midi(x) for x in mino], 2]],
                "seg": [[0, 3.75], [4.5, 8.25]]}
    if name == "intervals":
        ev, seg, t = [], [], 0.0
        for tg in [1, 2, 3, 4, 7]:
            ev += seq([0, tg], dur=0.75, start=t) + [[t + 1.6, [midi(0), midi(tg)], 1.2]]
            seg.append([t, t + 2.8])
            t += 3.6
        return {"ev": ev, "bpm": 90, "seg": seg}
    if name == "time_signatures":
        ev = [[float(i), [67], 0.9] for i in range(8)] + [[9.0 + i, [67], 0.9] for i in range(6)]
        clk = [[float(i), i % 4 == 0] for i in range(8)] + [[9.0 + i, i % 3 == 0] for i in range(6)]
        return {"ev": ev, "clk": clk, "bpm": 92, "seg": [[0, 8], [9, 15]]}
    return None


def _figure(name, lang):
    t = T[lang]
    nm = NAMES[lang]
    if name == "treble_lines":
        return fig('<div class="row">%s%s</div>' % (
            seg_svg(staff_notes(lang, "treble", [2, 4, 6, 8, 10], t["lines"], highlight=[4], heading=t["lines"]), 0),
            seg_svg(staff_notes(lang, "treble", [3, 5, 7, 9], t["spaces"], heading=t["spaces"]), 1)))
    if name == "treble_landmarks":
        return fig(staff_notes(lang, "treble", [0, 4, 10], t["treble"], highlight=[0, 4, 10], spacing=60))
    if name == "bass_lines":
        return fig('<div class="row">%s%s</div>' % (
            seg_svg(staff_notes(lang, "bass", [-10, -8, -6, -4, -2], t["lines"], highlight=[-4], heading=t["lines"]), 0),
            seg_svg(staff_notes(lang, "bass", [-9, -7, -5, -3], t["spaces"], heading=t["spaces"]), 1)))
    if name == "bass_vs_treble":
        a = Staff("treble", 150)
        b = Staff("bass", 150)
        a.heading(t["treble"])
        b.heading(t["bass"])
        for st, steps in ((a, (2, 3)), (b, (-10, -9))):
            for i, s in enumerate(steps):
                st.note(70 + i * 44, s, color=ACCENT if i == 0 else INK)
                st.label(74 + i * 44, nm[s % 7], color=ACCENT if i == 0 else INK, bold=True)
        return fig('<div class="row">%s%s</div>' % (seg_svg(a.svg(title=t["treble"]), 0), seg_svg(b.svg(title=t["bass"]), 1)), t["same_place"])
    if name == "middle_c":
        a = Staff("treble", 130)
        b = Staff("bass", 130)
        a.note(74, 0, color=ACCENT)
        b.note(74, 0, color=ACCENT)
        a.label(78, t["middle_c"], color=ACCENT, bold=True)
        b.label(78, t["middle_c"], color=ACCENT, bold=True)
        a.heading(t["treble"])
        b.heading(t["bass"])
        return fig('<div class="row">%s%s</div>' % (a.svg(title=t["treble"]), b.svg(title=t["bass"])))
    if name == "keyboard_names":
        return fig(keyboard(lang), " ".join(nm))
    if name == "rhythm_cards":
        return rhythm_cards(lang)
    if name == "time_signatures":
        return time_signatures(lang)
    if name == "major_scale":
        marks = [t["whole"], t["whole"], t["half"], t["whole"], t["whole"], t["whole"], t["half"]]
        return fig(keyboard(lang, marks=marks), t["steps_legend"])
    if name == "sharps":
        return fig(key_signature(lang, "sharps"))
    if name == "flats":
        return fig(key_signature(lang, "flats"))
    if name == "chords":
        return fig('<div class="row">%s%s</div>' % (
            seg_svg(chord(lang, [7, 9, 11], t["major"]), 0), seg_svg(chord(lang, [5, 7, 9], t["minor"]), 1)))
    if name == "intervals":
        # Une petite portée par intervalle : elles passent à la ligne sur téléphone.
        svgs = []
        for tg, lab in zip([1, 2, 3, 4, 7], t["intervals"]):
            st = Staff("treble", 116)
            st.note(56, 0)
            st.note(84, tg, color=ACCENT)
            st.label(74, lab, bold=True, y=st.bottom_y + 40)
            # data-seg : la portée s'encadre pendant que son intervalle sonne.
            svgs.append(seg_svg(st.svg(height=140, title=lab), len(svgs)))
        return fig('<div class="row">%s</div>' % "".join(svgs))
    raise KeyError(name)


# --- Les airs écrits : durées, points, silences, prolongations (1.25) --------
# Une mesure s'écrit comme dans l'app (`.tune`, `.score` des leçons) :
# "C4:3 D4 | E4:1.5 D4:0.5 C4:2 |]" — la durée en temps après « : » (1 par
# défaut), « r » pour un silence, « ~ » pour une prolongation vers la note
# suivante, « | » pour une barre, « |] » pour la double barre de fin.
LETTERS = "CDEFGAB"
NOTE_GLYPH = {4.0: "noteWhole", 3.0: "noteHalfUp", 2.0: "noteHalfUp", 1.5: "noteQuarterUp",
              1.0: "noteQuarterUp", 0.5: "note8thUp"}
REST_GLYPH = {4.0: "restWhole", 2.0: "restHalf", 1.0: "restQuarter", 0.5: "rest8th"}


def parse_voice(text):
    """Une voix → [(début en temps, durée, pas diatonique ou None, altération, lié)], fin."""
    events, t = [], 0.0
    for tok in text.split():
        if tok in ("|", "|]"):
            continue
        tie = tok.endswith("~")
        tok = tok.rstrip("~")
        pitch, _, dur = tok.partition(":")
        dur = float(dur) if dur else 1.0
        if pitch == "r":
            events.append((t, dur, None, 0, False))
        else:
            alter = {"#": 1, "b": -1}.get(pitch[1], 0) if len(pitch) == 3 else 0
            step = step_of(LETTERS.index(pitch[0]), int(pitch[-1]))
            events.append((t, dur, step, alter, tie))
        t += dur
    return events, t


def layout(voices, beats_per_bar, x0):
    """x de chaque début de note et de chaque barre, communs aux voix (grande
    portée : ce qui se joue ensemble est aligné). L'écart suit la durée."""
    total = max(end for _, end in voices)
    points = sorted({e[0] for evs, _ in voices for e in evs} |
                    {float(b) for b in range(0, int(total) + 1, beats_per_bar)})
    xs, x = {}, x0
    for i, p in enumerate(points):
        xs[p] = x
        if i + 1 < len(points):
            x += 24 + 30 * (points[i + 1] - p)
    return xs, total


def draw_voice(st, events, xs, beats_per_bar, total, ev_out):
    """Dessine une voix sur sa portée ; ajoute ses notes au programme d'écoute."""
    ties = []
    held = {}  # pas lié → début de la première note (la seconde ne se rejoue pas)
    for i, (t, dur, step, alter, tie) in enumerate(events):
        x = xs[t]
        if step is None:
            g = REST_GLYPH[dur]
            mid = st.y(st.bottom_step + 4)
            if g == "restWhole":
                y = st.y(st.bottom_step + 6)
            elif g == "restHalf":
                y = mid
            else:
                b = G[g]["bbox"]
                y = mid + (b[1] + b[3]) / 2.0 * GAP / 250.0
            st.parts.append(glyph(g, x, y))
            continue
        m = midi(step) + alter
        y = st.y(step)
        start = held.pop((step, alter), None)
        if start is None:
            # La note sonne jusqu'au bout de ses prolongations.
            length, j = dur, i
            while events[j][4] and j + 1 < len(events):
                j += 1
                length += events[j][1]
            ev_out.append([t, [m], length * 0.95])
            start = t
        if tie:
            held[(step, alter)] = start
            ties.append((x, xs[events[i + 1][0]], y))
        st.parts.append(halo(x, y, m, times=[start]))
        st.ledgers(x, step)
        if alter:
            st.parts.append(glyph("accidentalSharp" if alter > 0 else "accidentalFlat", x - 13, y))
        st.parts.append(glyph(NOTE_GLYPH[dur], x, y))
        if dur in (3.0, 1.5):
            on_line = (step - st.bottom_step) % 2 == 0
            st.parts.append(glyph("augmentationDot", x + 19, y - (GAP / 2.0 if on_line else 0)))
    for x1, x2, y in ties:
        # La liaison passe sous les têtes (hampes en haut), en croissant plein.
        a, b, yy = x1 + 9, x2 + 5, y + 7
        mx = (a + b) / 2.0
        st.parts.append('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1fZ" fill="%s"/>' % (
            a, yy, mx, yy + 12, b, yy, mx, yy + 8.5, a, yy, INK))
    for b in range(beats_per_bar, int(total) + 1, beats_per_bar):
        bx = xs[float(b)] - 14
        if b == int(total):
            st.parts.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="1.2"/>' % (
                bx - 5, st.top, bx - 5, st.bottom_y, LINE))
            st.parts.append('<rect x="%.1f" y="%d" width="4" height="%d" fill="%s"/>' % (
                bx - 1, st.top, 4 * GAP, LINE))
        else:
            st.parts.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="1.4"/>' % (
                bx, st.top, bx, st.bottom_y, LINE))


def tune(text, beats_per_bar=4, title=""):
    """Un air écrit sur une portée de sol, avec sa mesure. → (svg, programme)."""
    events, total = parse_voice(text)
    xs, total = layout([(events, total)], beats_per_bar, 96)
    width = int(xs[total] - 14 + 10)
    st = Staff("treble", width, timesig=(beats_per_bar, 4))
    ev = []
    draw_voice(st, events, xs, beats_per_bar, total, ev)
    clk = [[float(b), b % beats_per_bar == 0] for b in range(int(total))]
    return st.svg(height=112, title=title), {"ev": ev, "clk": clk, "bpm": 76}


def grand_staff(rh, lh, title=""):
    """La grande portée du piano : main droite en clé de sol, main gauche en
    clé de fa, reliées par l'accolade. Ce qui se joue ensemble est aligné."""
    r_ev, r_end = parse_voice(rh)
    l_ev, l_end = parse_voice(lh)
    xs, total = layout([(r_ev, r_end), (l_ev, l_end)], 4, 110)
    width = int(xs[total] - 14 + 10)
    top, between = 24, 64
    up = Staff("treble", width, top=top, timesig=(4, 4))
    low = Staff("bass", width, top=top + 4 * GAP + between, timesig=(4, 4))
    ev = []
    draw_voice(up, r_ev, xs, 4, total, ev)
    draw_voice(low, l_ev, xs, 4, total, ev)
    # Les deux portées décalées pour laisser la place à l'accolade.
    shift = 16
    h = low.bottom_y - up.top
    s = GAP / 250.0
    brace = '<path d="%s" transform="translate(9 %.1f) scale(%.4f %.4f)" fill="%s"/>' % (
        G["brace"]["d"], low.bottom_y, s * 2.4, -h / 1000.0, INK)
    left = '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.4"/>' % (
        shift + 4, up.top, shift + 4, low.bottom_y, LINE)
    # Les barres traversent l'espace entre les portées, comme sur une partition de piano.
    bars = "".join('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="1.4"/>' % (
        xs[float(b)] - 14 + shift, up.bottom_y, xs[float(b)] - 14 + shift, low.top, LINE)
        for b in range(4, int(total), 4))
    # La double barre de fin traverse aussi.
    fx = xs[total] - 14 + shift
    bars += ('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="1.2"/>'
             '<rect x="%.1f" y="%d" width="4" height="%d" fill="%s"/>') % (
        fx - 5, up.bottom_y, fx - 5, low.top, LINE, fx - 1, up.bottom_y, low.top - up.bottom_y, LINE)
    W, H = width + shift, low.bottom_y + 30
    svg = ('<svg class="staff" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s" '
           'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Helvetica,Arial,sans-serif">'
           '%s%s<g transform="translate(%d 0)">%s%s</g>%s</svg>') % (
        W, H, W, H, esc(title), brace, left, shift, "".join(up.parts), "".join(low.parts), bars)
    return svg, {"ev": ev, "bpm": 72}


# Les airs des leçons de l'app (chapitres 15 et 16), recopiés tels quels.
TUNES = {
    "dotted": "C4:3 D4 | E4:1.5 D4:0.5 C4:2 |]",
    "tie": "G4:2 E4:2~ | E4:2 C4:2 |]",
    "rests_bar": "E4 r G4 r | C4:2 r:2 |]",
}
GRAND = {
    "grand_staff": ("E4 D4 C4:2 |]", "C3:4 |]"),
    "grand_staff_tie": ("G4:2 E4:2~ | E4:2 C4:2 |]", "C3:4 | C3:4 |]"),
}


def put(st, x, step, alter=0, color=INK, glyph_name="noteheadBlack", times=None):
    """Une tête de note, avec son altération écrite et son halo d'écoute."""
    st.parts.append(halo(x, st.y(step), midi(step) + alter, times=times))
    st.ledgers(x, step)
    if alter:
        st.parts.append(glyph("accidentalSharp" if alter > 0 else "accidentalFlat", x - 13, st.y(step), fill=color))
    st.parts.append(glyph(glyph_name, x, st.y(step), fill=color))


def minor_scales(lang):
    """La mineure de la, naturelle, harmonique (sol♯), mélodique en montant (fa♯, sol♯)."""
    t = T[lang]
    out = []
    raised = {"natural": {}, "harmonic": {11: 1}, "melodic": {10: 1, 11: 1}}
    for i, form in enumerate(("natural", "harmonic", "melodic")):
        st = Staff("treble", 62 + 8 * 38 + 4)
        st.heading(t["minor_forms"][i])
        for k, s in enumerate(range(5, 13)):
            x = 64 + k * 38
            alt = raised[form].get(s, 0)
            color = ACCENT if alt else INK
            put(st, x, s, alt, color)
            name = NAMES[lang][s % 7] if not alt else SHARPS[lang]["FCGDAEB".index(LETTERS[s % 7])]
            st.label(x + 5, name, color=color, bold=bool(alt), size=12)
        out.append(seg_svg(st.svg(title=t["minor_forms"][i]), i))
    return fig('<div class="row">%s</div>' % "".join(out))


def degrees(lang):
    """La gamme de do majeur et le rang de chaque note ; tonique, dominante et sensible en couleur."""
    st = Staff("treble", 64 + 8 * 40)
    marks = ["I", "II", "III", "IV", "V", "VI", "VII", "I"]
    for k in range(8):
        x = 66 + k * 40
        color = ACCENT if k in (0, 4, 6, 7) else INK
        put(st, x, k, color=color)
        st.label(x + 5, NAMES[lang][k % 7], color=color, size=12)
        st.label(x + 5, marks[k], color=color, bold=True, y=st.bottom_y + 58, size=14)
    return fig(st.svg(height=150, title=" ".join(marks)))


def inversions(lang):
    """Do majeur dans ses trois positions ; la note du bas en couleur."""
    t = T[lang]
    out = []
    for i, steps in enumerate(([0, 2, 4], [2, 4, 7], [4, 7, 9])):
        st = Staff("treble", 150)
        for k, s in enumerate(steps):
            put(st, 72, s, color=ACCENT if k == 0 else INK)
        st.label(77, t["inversions"][i], bold=True)
        st.label(77, " ".join(NAMES[lang][s % 7] for s in steps), y=st.bottom_y + 58, size=12)
        out.append(seg_svg(st.svg(height=160, title=t["inversions"][i]), i))
    return fig('<div class="row">%s</div>' % "".join(out))


def program_new(name):
    if name == "minor_scales":
        ev, seg, t = [], [], 0.0
        for raised in ({}, {11: 1}, {10: 1, 11: 1}):
            ev += [[t + k * 0.75, [midi(s) + raised.get(s, 0)], 0.75] for k, s in enumerate(range(5, 13))]
            seg.append([t, t + 6])
            t += 7
        return {"ev": ev, "seg": seg, "bpm": 96}
    if name == "degrees":
        return {"ev": seq(range(0, 8), dur=0.75), "bpm": 88}
    if name == "inversions":
        ev, seg, t = [], [], 0.0
        for steps in ([0, 2, 4], [2, 4, 7], [4, 7, 9]):
            ev += seq(steps, dur=0.5, start=t) + [[t + 1.75, [midi(s) for s in steps], 2]]
            seg.append([t, t + 3.75])
            t += 4.5
        return {"ev": ev, "seg": seg}
    return None


def figure(name, lang):
    """Le dessin, avec son bouton d'écoute quand il y en a un."""
    if name in TUNES or name in GRAND:
        svg, prog = tune(TUNES[name]) if name in TUNES else grand_staff(*GRAND[name])
        cap = T[lang]["grand_cap"] if name in GRAND else ""
        out = fig(svg, cap)
        return out[:-len("</figure>")] + play_button(lang, prog["ev"], prog.get("bpm", 80), prog.get("clk")) + "</figure>"
    if name == "minor_scales":
        out = minor_scales(lang)
    elif name == "degrees":
        out = degrees(lang)
    elif name == "inversions":
        out = inversions(lang)
    else:
        out = _figure(name, lang)
    prog = program_new(name) or program(name)
    if prog and out.endswith("</figure>"):
        out = out[:-len("</figure>")] + play_button(lang, prog["ev"], prog.get("bpm", 80), prog.get("clk"), prog.get("seg")) + "</figure>"
    return out
