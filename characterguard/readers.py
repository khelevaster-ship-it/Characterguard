"""Read a dialogue script into (speaker, line, where) rows. Handles CSV and JSON exports (including Unreal Data Tables),
Yarn Spinner, Ink and plain 'NAME: line' scripts, and screenplay-style scripts. AI-made (Claude), 2026."""
import csv, io, json, re
from pathlib import Path

SPEAKER_KEYS = ['speaker', 'character', 'speakername', 'speaker_name', 'charactername', 'character_name', 'speakerid', 'speaker_id',
                'characterid', 'character_id', 'charid', 'who', 'actor', 'name']
TEXT_KEYS = ['text', 'line', 'dialogue', 'dialoguetext', 'dialogue_text', 'sourcestring', 'source_string', 'subtitle', 'english', 'en']
COLON = re.compile(r"^\s*([^\W\d_][\w .'\-]{0,30}?)\s*(?:\([^)]{0,60}\))?\s*:\s+(.+?)\s*$")   # NAME (whispering): text reads as NAME
CAPS = re.compile(r"^\s*([A-ZÀ-ÖØ-Þ][A-ZÀ-ÖØ-Þ .'\-]{1,30})\s*(\(.*\))?\s*$")
TRANSITION = re.compile(r"^(?:[A-Z][A-Z .'\-]{1,30}:|FADE (?:IN|OUT)\.?|THE END\.?)$")      # CUT TO:, DISSOLVE TO:, FADE OUT.
MARKUP = [re.compile(r"<<.*?>>"), re.compile(r"\{.*?\}"), re.compile(r"\[[^\]]*\]"), re.compile(r"#(?!\d)\S+"), re.compile(r"<[^>]+>")]

class ScriptError(Exception):
    """A problem with the script, said in plain words."""

class Rows(list):
    """The rows read, plus what the reader took out (`removed`) and every non-blank line it did not read as dialogue
    (`unread`: (where, reason, text)), for the "Check the reading first" notes."""
    def __init__(self, *a):
        super().__init__(*a); self.removed = []; self.unread = []

def clean(t, removed=None):
    t = re.sub(r"\s*->\s*[\w.]+\s*$", '', t)              # an Ink divert at the end of a line is not spoken
    for k, m in enumerate(MARKUP):
        if k in (1, 2, 4) and removed is not None:          # {..}, [..], <..> can hold words; #tags and <<commands>> cannot
            removed.extend(x for x in m.findall(t) if re.search(r"[^\W\d_]{2}", x))
        t = m.sub('', t)
    return re.sub(r"\s+", ' ', t).strip()

MIDLINE = re.compile(r"[.!?]\s+([A-Z][A-Za-z'\-]{1,20}):\s+\S")

def reading_notes(rows):
    """What a writer should check about how the script was read: nothing here is guessed away silently."""
    from collections import Counter
    notes = []
    count = Counter(same_name(s) for s, _, _ in rows)
    few = [(s, w) for s, _, w in rows if count[same_name(s)] <= 2]
    if few:
        notes.append(f"{len(few)} line(s) belong to a speaker seen only once or twice. If any is narration or a stage "
                     f"direction rather than a character, take it out or mark it: " +
                     '; '.join(f"'{s}' at {w}" for s, w in few[:6]) + ('...' if len(few) > 6 else ''))
    LABELS = ('NARRATOR', 'NARRATION', 'DIRECTION', 'STAGE', 'ACTION', 'DESCRIPTION', 'NOTE', 'SFX', 'SOUND', 'SCENE')
    lab = sorted({s for s, _, _ in rows if any(x in same_name(s) for x in LABELS)})
    if lab:
        notes.append(f"Speaker label(s) that look like narration or directions, read as characters: " + ', '.join(lab) +
                     ". If they are not spoken by a character, take them out so they do not count as a voice.")
    two = [(s, w) for s, line, w in rows if MIDLINE.search(line)]
    if two:
        notes.append(f"{len(two)} line(s) may hold a second speaker inside them (a 'Name:' after a full stop). They were "
                     f"read as one speech: " + '; '.join(f"{s} at {w}" for s, w in two[:6]) + ('...' if len(two) > 6 else ''))
    removed = getattr(rows, 'removed', [])
    if removed:
        words = sum(len(x.split()) for x in removed)
        notes.append(f"Markup cleaning removed {len(removed)} bracketed or tagged bit(s), {words} word(s) in all, for "
                     f"example: " + ', '.join(repr(x[:40]) for x in removed[:4]) + ". If any of that is spoken dialogue, "
                     f"rewrite it without the brackets.")
    by = {}
    for where, why, text in getattr(rows, 'unread', []): by.setdefault(why, []).append((where, text))
    for why, xs in by.items():
        notes.append(f"{len(xs)} line(s) not read as dialogue ({why}): " + '; '.join(f"{w} '{t[:50]}'" for w, t in xs[:5]) +
                     ('...' if len(xs) > 5 else '') + ". If any is spoken by a character, give it a speaker ('NAME: line').")
    return notes

def _pick(keys, wanted, items=None):
    low = {k.lower().replace(' ', ''): k for k in keys}
    for w in wanted:
        if w in low:
            k = low[w]
            vals = [str(x.get(k, '')).strip() for x in items or [] if str(x.get(k, '')).strip()]
            if items is not None and len(vals) > 5 and len(set(vals)) == len(vals): continue   # a row key, not a speaker
            return k
    return None

def _rows_from_dicts(items, src, skeys=SPEAKER_KEYS, tkeys=TEXT_KEYS):
    items = [x for x in items if isinstance(x, dict)]
    if not items: raise ScriptError(f"{src}: no rows found. Each row needs a speaker and a line of text.")
    keys = set().union(*[x.keys() for x in items])
    sk, tk = _pick(keys, skeys, items), _pick(keys, tkeys)
    if not sk or not tk:
        raise ScriptError(f"{src}: couldn't tell which column is the speaker and which is the line. Columns found: "
                          f"{', '.join(sorted(keys))}. Rename them to 'Speaker' and 'Text', or run with --speaker NAME --text NAME.")
    rows = Rows()
    for i, x in enumerate(items):
        who, line = str(x.get(sk) or '').strip(), str(x.get(tk) or '').strip()
        if who and line: rows.append((who, clean(line, rows.removed), f"row {i + 2}"))
        elif line: rows.unread.append((f"row {i + 2}", 'no speaker', line))
    return rows

def read_script(path, speaker=None, text=None):
    p = Path(path)
    if not p.exists(): raise ScriptError(f"{path}: file not found. Check the name and folder.")
    raw = p.read_text(encoding='utf-8-sig', errors='replace')
    ext = p.suffix.lower()
    sk = ([speaker.lower().replace(' ', '')] if speaker else []) + SPEAKER_KEYS
    tk = ([text.lower().replace(' ', '')] if text else []) + TEXT_KEYS
    if ext in ('.csv', '.tsv'):
        rows = _rows_from_dicts(list(csv.DictReader(io.StringIO(raw), delimiter='\t' if ext == '.tsv' else ',')), p.name, sk, tk)
    elif ext == '.json':
        try: d = json.loads(raw)
        except json.JSONDecodeError as e: raise ScriptError(f"{p.name}: this isn't valid JSON (line {e.lineno}). Re-export it from your tool.")
        if isinstance(d, dict):
            d = next((v for v in d.values() if isinstance(v, list)), [dict(v, _key=k) for k, v in d.items() if isinstance(v, dict)])
        rows = _rows_from_dicts(d, p.name, sk, tk)
    else:
        rows = _rows_from_text(raw, yarn=ext == '.yarn')
    kept = Rows(r for r in rows if r[0] and r[1]); kept.removed, kept.unread = rows.removed, rows.unread
    rows = kept
    if not rows:
        raise ScriptError(f"{p.name}: no dialogue lines found. Lines should look like 'ORLA: We cross at dawn.' "
                          f"or be a CSV/JSON export with Speaker and Text columns.")
    return rows

SKIP = ('//', '===', '---', 'title:', 'tags:', 'position:', 'VAR ', 'CONST ', 'INCLUDE ', 'EXTERNAL ', '~', '##', '<<', '= ')

def _rows_from_text(raw, yarn=False):
    rows, who = Rows(), None
    for n, line in enumerate(raw.splitlines(), 1):
        s, where = line.strip(), f"line {n}"
        if not s: who = None; continue
        if s.startswith(SKIP) or (not yarn and re.fullmatch(r"->\s*[A-Za-z_]\w*(?:\.\w+)?", s)) or re.fullmatch(r"#\S+(\s+#\S+)*", s): continue   # structure, not speech
        option = s.startswith('->')                       # a Yarn option
        s = re.sub(r"^(?:->|[*+\-]+)\s*", '', s)              # Yarn options, Ink choices and gathers
        s = re.sub(r"^\[[^\]]*\]\s*(?:\([^)]*\)\s*)?(?=[^\W\d_][\w .'\-]{0,30}?\s*:\s)", '', s)   # Ink choice text before 'NAME:'
        m = COLON.match(s)
        if m and m.group(1).lower() not in ('note', 'title', 'scene', 'act', 'http', 'https'):
            rows.append((m.group(1).strip(), clean(m.group(2), rows.removed), where)); who = None; continue
        if TRANSITION.match(s): rows.unread.append((where, 'screenplay transition', s)); who = None; continue
        m = CAPS.match(s)
        if m and len(m.group(1).split()) <= 4 and not option: who = m.group(1).strip(); continue   # screenplay: NAME alone
        if who and s.startswith('('):
            rest = re.sub(r"^\([^)]*\)\s*", '', s)
            if not rest: rows.unread.append((where, 'direction in brackets', s)); continue
            s = rest
        text = clean(s, rows.removed)
        if not text: continue
        if who and not option: rows.append((who, text, where))
        else: rows.unread.append((where, 'Yarn option without a speaker' if option else 'no speaker (narration?)', text))
    return rows

def same_name(a):
    """ORLA, Orla and orla are one character."""
    return re.sub(r"\s+", ' ', a).strip().upper()
