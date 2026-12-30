"""Reading a kit story folder: scenes, briefs, cards, lines files, the bible's travel table, the cast grid and settings.
Plain Python, no packages. Everything here only reads; the checks live in record.py, cards.py, casting.py and phrases.py.
AI-made (Claude), 2026."""
import os, re, glob

def norm_name(n):
    return re.sub(r"\s+", ' ', n).strip().upper()

SCENE_ROW = re.compile(r"^\s*([^\W\d_][\w .'\-]{0,30}?)\s*:\s*(.*)$")

def read_scene_text(text):
    """Rows of a scene file: (speaker, line, row number). NARRATION rows keep the speaker 'NARRATION'. Lines starting with
    // are notes. A direction in brackets at the start of a line is dropped from the spoken text."""
    rows = []
    for n, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s or s.startswith('//') or s.startswith('#'): continue
        m = SCENE_ROW.match(s)
        if not m: continue
        who, line = norm_name(m.group(1)), m.group(2).strip()
        if who != 'NARRATION':
            line = re.sub(r"^\([^)]*\)\s*", '', line).strip()
        if line: rows.append((who, line, n))
    return rows

def speech(rows):
    return [r for r in rows if r[0] != 'NARRATION']

def narration(rows):
    return [r for r in rows if r[0] == 'NARRATION']

def _field(text, key):
    m = re.search(rf"^{re.escape(key)}[ \t]*:[ \t]*(.*)$", text, re.M | re.I)
    return m.group(1).strip() if m else ''

def _names(s):
    s = re.sub(r"\([^)]*\)", '', s)
    return [norm_name(x) for x in re.split(r"[,;]|\band\b", s) if x.strip()]

NOTHING = ('none', 'nothing', '-', 'n/a')     # "Uses objects: none" means no objects (Hesk story, 4 Dec)

def read_brief(text):
    """The parts of a brief the checks use: who, where, when, uses facts/objects, numbered points."""
    b = {'who': _names(_field(text, 'Who')), 'where': _field(text, 'Where').lower(), 'when': _field(text, 'When'),
         'facts': [], 'objects': [], 'points': [], 'voice_changes': _field(text, 'Meant changes of voice')}
    for part in re.split(r"[,;]", re.sub(r"\([^)]*\)", '', _field(text, 'Uses facts'))):
        m = re.match(r"\s*(?:([A-Z][\w .'\-]*?)\s+)?(F\d+)\s*$", part.strip())
        if m: b['facts'].append((norm_name(m.group(1)) if m.group(1) else None, m.group(2)))
    b['objects'] = [norm_name(x) for x in re.split(r"[,;]", re.sub(r"\([^)]*\)", '', _field(text, 'Uses objects')))
                    if x.strip() and x.strip().lower() not in NOTHING]
    pts = text.split('Points the scene must carry', 1)
    if len(pts) == 2:
        b['points'] = [m.group(1).strip() for m in re.finditer(r"^\s*\d+[.)]\s*(.+)$", pts[1], re.M) if m.group(1).strip()]
    return b

class Card:
    """A voice card. 'Never' words must not appear; 'Avoids' is read by people; approved lines are quoted with '> '."""
    def __init__(self, name, text):
        self.name, self.text = norm_name(name), text
        self.minor = _field(text, 'Minor').lower().startswith('y')
        self.never = [w.strip().lower() for w in re.split(r"[,;]", re.sub(r"\([^)]*\)", '', _field(text, 'Never'))) if w.strip()]
        self.avoids = _field(text, 'Avoids')
        self.wants = re.sub(r"\([^)]*\)", '', _field(text, 'Wants')).strip()
        self.argues_by_contrast = bool(re.search(r"By contrast[^:]*:\s*yes", text, re.I))
        self.approved = [m.group(1).strip() for m in re.finditer(r"^>\s*(.+)$", text, re.M) if m.group(1).strip()]
        self.lines = []          # the lines file's speech by this character (filled by Story)

    @property
    def bank(self):
        return ' '.join(self.approved + self.lines)

def read_travel(bible):
    """The bible's travel table: {(from, to): hours}, both directions."""
    out = {}
    for m in re.finditer(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*([\d.]+)\s*\|", bible, re.M):
        a, b, h = m.group(1).lower(), m.group(2).lower(), float(m.group(4))
        if a in ('from', '---') or set(a) <= set('-'): continue
        out[(a, b)] = out[(b, a)] = h
    return out

GRID_COLUMNS = ('sentences', 'words', 'manner', 'talk', 'mode', 'humour', 'sure')

def read_grid(text):
    """Rows of the cast grid with the fixed columns: {NAME: {column: value}}."""
    rows, head = {}, None
    for line in text.splitlines():
        if not line.strip().startswith('|'): continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if cells and cells[0].lower() == 'name': head = [c.lower() for c in cells]; continue
        if not head or set(''.join(cells)) <= set('-: '): continue
        if cells[0] and len(cells) >= len(head) - 1:
            rows[norm_name(cells[0])] = {h: (cells[i].lower() if i < len(cells) else '') for i, h in enumerate(head)}
    return rows

def read_settings(text):
    out = {}
    for line in text.splitlines():
        m = re.match(r"\s*(\w+)\s*=\s*(on|off)\b", line, re.I)
        if m: out[m.group(1).lower()] = m.group(2).lower() == 'on'
    return out

def _read(path):
    try:
        with open(path, encoding='utf-8-sig') as f: return f.read()
    except OSError: return ''

class Story:
    def __init__(self, folder):
        if not os.path.isdir(folder): raise FileNotFoundError(f"{folder}: no such story folder.")
        self.folder = folder
        self.bible = _read(os.path.join(folder, 'bible.md'))
        self.travel = read_travel(self.bible)
        self.settings = read_settings(_read(os.path.join(folder, 'settings.txt')))
        self.grid = read_grid(_read(os.path.join(folder, 'cast', 'CAST_GRID.md')))
        self.record_text = _read(os.path.join(folder, 'record.txt'))
        self.cards = {}
        for p in sorted(glob.glob(os.path.join(folder, 'cast', '*.md'))):
            base = os.path.basename(p)
            if base.startswith('_') or base.upper() == 'CAST_GRID.MD': continue
            text = _read(p)
            m = re.search(r"^#\s*(.+)$", text, re.M)
            card = Card(m.group(1) if m else base[:-3], text)
            lp = os.path.join(folder, 'cast', base[:-3] + '.lines.txt')
            card.lines = [l for w, l, _ in read_scene_text(_read(lp)) if w == card.name]
            self.cards[card.name] = card
        self.scenes, self.briefs = {}, {}
        for p in sorted(glob.glob(os.path.join(folder, 'scenes', '*.scene.txt'))):
            self.scenes[os.path.basename(p).split('.')[0]] = read_scene_text(_read(p))
        for p in sorted(glob.glob(os.path.join(folder, 'scenes', '*.brief.md'))):
            k = os.path.basename(p).split('.')[0]
            if not k.startswith('_'): self.briefs[k] = read_brief(_read(p))

    def on(self, check):
        return self.settings.get(check, False)

    def scene_ids(self):
        return sorted(set(self.scenes) | set(self.briefs), key=lambda s: (len(s), s))

    def note_path(self, scene, kind):
        return os.path.join(self.folder, 'notes', f"{scene}.{kind}.md")
