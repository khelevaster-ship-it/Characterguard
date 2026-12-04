"""Voices in a kit story: the cast grid, audition checks, the voice check against each character's kept lines (kit step 7)
and the sound-alike check (step 9). Uses the same engine as the drift checker (core.py: common words and 4-letter
patterns, Cosine Delta). Lines are set on old plays (evidence/PASSLINES_v0.4.md, RESULTS_v0.4.md). Notes only, never a
score shown to the writer. AI-made (Claude), 2026."""
import os, re
from .core import Library, tokens, cosine_distance, word_count
from .story import speech, GRID_COLUMNS

HERE = os.path.dirname(os.path.abspath(__file__))
MEASURES = os.path.join(HERE, 'measures.json.gz')

# Lines set on the 7 calibration plays (RESULTS_v0.4.md). Distances are the mean Cosine Delta over the engine's two spaces.
# All three tests FAILED their pass lines (C1 70.7% of 75%; V1 caught 32.1% of 50%; S1 flattened 41.7% of 50%), so the
# voice check and the sound-alike check are OFF by default and are notes only when switched on.
TOO_CLOSE = 0.8638    # audition (420 words) vs another character's bank (1,250): 10th percentile of different characters
TOO_FAR = 1.0330      # 99th percentile of different characters: sounds like another play altogether
VOICE_FLAG = 2.0025   # V1 attempt 2: scaled own-bank distance minus nearest other's; 92.5th percentile of in-voice blocks
ALIKE = 0.8948        # S1: two characters' recent 600 words closer than the 10th percentile of different characters
BANK_WORDS = 1250     # words of kept lines a character needs before the voice check judges them
PROBE_MIN = 120       # words a scene must give a character before their lines are judged (fewer are pooled with the last scene)

_LIB = None
def _lib():
    global _LIB
    if _LIB is None: _LIB = Library(MEASURES)
    return _LIB

def vec(text):
    tk = tokens(text) if isinstance(text, str) else text
    return [sp.zvec(tk) for sp in _lib().spaces]

def dist(a, b):
    """Mean Cosine Delta between two texts (or their vectors) over both spaces."""
    va = a if isinstance(a, list) and a and isinstance(a[0], list) else vec(a)
    vb = b if isinstance(b, list) and b and isinstance(b[0], list) else vec(b)
    return sum(cosine_distance(x, y) for x, y in zip(va, vb)) / len(va)

def words(text):
    return word_count(tokens(text))

# ---------- the grid ----------

def grid_report(story):
    """Which combinations of the fixed grid columns are taken, which pairs sharing scenes differ on fewer than three
    columns, and unknown values. Returns a dict of lists."""
    rows = story.grid
    out = {'close_pairs': [], 'bad_values': [], 'taken': {}, 'missing': []}
    allowed = {'sentences': {'short', 'mixed', 'long'}, 'words': {'plain', 'ornate'}, 'manner': {'blunt', 'sly'},
               'talk': {'terse', 'talkative'}, 'mode': {'asks', 'tells'}, 'humour': {'none', 'dry', 'warm', 'sharp'},
               'sure': {'sure', 'hedging'}}
    for name, r in rows.items():
        for c in GRID_COLUMNS:
            v = r.get(c, '')
            if v and v not in allowed[c]: out['bad_values'].append((name, c, v))
        key = tuple(r.get(c, '') for c in ('manner', 'talk'))
        out['taken'].setdefault(' and '.join(k for k in key if k) or '(blank)', []).append(name)
    names = sorted(rows)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            share = b.lower() in rows[a].get('shares scenes with', '') or a.lower() in rows[b].get('shares scenes with', '')
            if not share: continue
            diff = sum(1 for c in GRID_COLUMNS if rows[a].get(c) and rows[b].get(c) and rows[a][c] != rows[b][c])
            if diff < 3: out['close_pairs'].append((a, b, diff))
    out['missing'] = sorted(n for n, c in story.cards.items() if n not in rows)
    combos = [f"{m} and {t}" for m in ('blunt', 'sly') for t in ('terse', 'talkative')]
    out['open'] = [c for c in combos if c not in out['taken']]
    return out

def name_lookalikes(names):
    """Pairs of names that look alike: same first letter and length within one and sharing most letters, or one inside
    the other."""
    out, ns = [], sorted({n.upper() for n in names})
    for i, a in enumerate(ns):
        for b in ns[i + 1:]:
            fa, fb = a.split()[-1], b.split()[-1]
            same = fa in fb or fb in fa
            if not same and fa[0] == fb[0] and abs(len(fa) - len(fb)) <= 1:
                common = sum(1 for x, y in zip(fa, fb) if x == y)
                same = common >= max(len(fa), len(fb)) - 2
            if same: out.append((a, b))
    return out

# ---------- auditions ----------

def read_audition(path, name):
    from .story import read_scene_text
    with open(path, encoding='utf-8-sig') as f: raw = f.read()
    scenes, cur = [], []
    for line in raw.splitlines():
        if line.strip().startswith('//'):
            if cur: scenes.append(cur)
            cur = []
            continue
        cur.append(line)
    if cur: scenes.append(cur)
    by_scene = [' '.join(l for w, l, _ in read_scene_text('\n'.join(s)) if w == name.upper()) for s in scenes]
    return [s for s in by_scene if s.strip()]

def tic(scene_texts, n=3, share=0.5):
    """A phrase of n+ words repeated in at least half of the audition's scenes."""
    seen = {}
    for i, t in enumerate(scene_texts):
        w = re.findall(r"[a-z']+", t.lower())
        for g in {' '.join(w[j:j + n]) for j in range(len(w) - n + 1)}: seen.setdefault(g, set()).add(i)
    k = len(scene_texts)
    return sorted(g for g, s in seen.items() if k >= 3 and len(s) >= max(2, share * k))

def audition_report(story, name):
    """For each audition of NAME: "Never" words, AI habits, tics, and closeness to each cast bank."""
    from . import habits
    folder = os.path.join(story.folder, 'cast', 'auditions')
    card = story.cards.get(name.upper())
    out = []
    for fn in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        m = re.match(rf"{re.escape(name)}\.(\w+)\.txt$", fn, re.I)
        if not m: continue
        scenes = read_audition(os.path.join(folder, fn), name)
        text = ' '.join(scenes)
        r = {'audition': m.group(1).upper(), 'words': words(text), 'never': [], 'habits': habits.find(text), 'tics': tic(scenes),
             'too_close': [], 'too_far': [], 'nearest': None}
        if card:
            low = ' ' + ' '.join(re.findall(r"[a-z']+", text.lower())) + ' '
            r['never'] = [w for w in card.never if ' ' + w + ' ' in low]
        ds = {}
        for other, oc in story.cards.items():
            if other == name.upper() or oc.minor or words(oc.bank) < 400: continue
            ds[other] = dist(text, oc.bank)
        if ds:
            r['nearest'] = min(ds, key=ds.get)
            r['too_close'] = sorted(o for o, d in ds.items() if d < TOO_CLOSE)
            r['too_far'] = sorted(o for o, d in ds.items() if d > TOO_FAR) if len(ds) == sum(1 for d in ds.values() if d > TOO_FAR) else []
        out.append(r)
    return out

# ---------- the voice check against the bank (V1) ----------

def banks(story):
    """Main characters with enough kept lines: {NAME: bank vector}."""
    out = {}
    for n, c in story.cards.items():
        if not c.minor and words(c.bank) >= BANK_WORDS: out[n] = vec(c.bank)
    return out

def scaled(probe, pool):
    """Distance from a probe to every bank in the pool, put on the pool's own scale in each space (the drift checker's
    method), then averaged over the two spaces. {key: scaled distance}."""
    import math
    v = probe if isinstance(probe, list) and probe and isinstance(probe[0], list) else vec(probe)
    total = {k: 0.0 for k in pool}
    for i in range(len(v)):
        d = {k: cosine_distance(v[i], b[i]) for k, b in pool.items()}
        m = sum(d.values()) / len(d); s = math.sqrt(sum((x - m) ** 2 for x in d.values()) / len(d)) or 1e-9
        for k in pool: total[k] += (d[k] - m) / s / len(v)
    return total

def voice_score(probe, own, others, raw=False):
    """Own-bank distance minus the nearest other bank's (attempt 2: on the cast's scale; raw=True gives attempt 1).
    Above VOICE_FLAG: flagged. Returns (score, nearest other, its distance)."""
    v = vec(probe)
    if not others: return dist(v, own), None, None
    if raw:
        d_own, d_oth = dist(v, own), {k: dist(v, b) for k, b in others.items()}
    else:
        sc = scaled(v, dict(others, __own__=own)); d_own = sc.pop('__own__'); d_oth = sc
    k = min(d_oth, key=d_oth.get)
    return d_own - d_oth[k], k, d_oth[k]

def voice_check(story, sc, bank=None):
    """Each main character's lines in scene `sc` against their bank. Lines under PROBE_MIN words are pooled with that
    character's lines in the scenes before, up to PROBE_MIN. Returns [{'who','score','nearer','flag','words'}]."""
    bank = bank if bank is not None else banks(story)
    ids = story.scene_ids()
    upto = ids[:ids.index(sc) + 1] if sc in ids else [sc]
    out = []
    for who in sorted({w for w, _, _ in speech(story.scenes.get(sc, []))}):
        if who not in bank: continue
        text, used = [], []
        for s in reversed(upto):
            mine = [l for w, l, _ in speech(story.scenes.get(s, [])) if w == who]
            if not mine: continue
            text = mine + text; used.append(s)
            if words(' '.join(text)) >= PROBE_MIN: break
        probe = ' '.join(text)
        if words(probe) < PROBE_MIN: continue
        score, k, _ = voice_score(probe, bank[who], {o: b for o, b in bank.items() if o != who})
        out.append({'who': who, 'score': round(score, 3), 'nearer': k, 'flag': score > VOICE_FLAG,
                    'words': words(probe), 'scenes': list(reversed(used))})
    return out

# ---------- sound-alike (S1) ----------

def recent_lines(story, who, n_words=600, upto=None):
    ids = story.scene_ids()
    if upto in ids: ids = ids[:ids.index(upto) + 1]
    out = []
    for s in reversed(ids):
        out = [l for w, l, _ in speech(story.scenes.get(s, [])) if w == who] + out
        if words(' '.join(out)) >= n_words: break
    return ' '.join(out)

def sound_alike(story, upto=None):
    """Pairs of main characters whose last ~600 words each sit closer together than ALIKE, with their bank distance for
    comparison. Each pair needs 300+ recent words each."""
    names = sorted(n for n, c in story.cards.items() if not c.minor)
    rec = {n: recent_lines(story, n, upto=upto) for n in names}
    out = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if words(rec[a]) < 300 or words(rec[b]) < 300: continue
            d = dist(rec[a], rec[b])
            if d < ALIKE:
                ca, cb = story.cards[a].bank, story.cards[b].bank
                was = dist(ca, cb) if words(ca) >= 400 and words(cb) >= 400 else None
                out.append({'a': a, 'b': b, 'now': round(d, 3), 'banks': round(was, 3) if was is not None else None})
    return out
