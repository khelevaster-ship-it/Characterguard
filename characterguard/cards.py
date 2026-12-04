"""Card rules (kit step 3): "Never" words, copied lines, and brief points that may be missing. Narration is kept apart
from speech everywhere (story.read_scene_text marks it). Notes only, never a score. AI-made (Claude), 2026."""
import re
from .story import speech

def _norm(s):
    return ' '.join(re.findall(r"[a-z0-9]+(?:'[a-z]+)?", s.lower().replace('’', "'")))

def never_words(story, sc):
    """Lines where a character says a word or phrase on their card's "Never" list (must fix)."""
    out = []
    for who, line, n in speech(story.scenes.get(sc, [])):
        card = story.cards.get(who)
        if not card: continue
        low = ' ' + _norm(line) + ' '
        for w in card.never:
            if w and ' ' + _norm(w) + ' ' in low:
                out.append({'scene': sc, 'row': n, 'who': who, 'word': w, 'line': line})
    return out

def _shingles(text, k=8):
    w = _norm(text).split()
    return {' '.join(w[i:i + k]) for i in range(len(w) - k + 1)}

def copied_lines(story, sc, k=8):
    """Speech that repeats an approved line, a practice line, or an earlier scene word for word (8 words or more in a row,
    or a whole line of 5 words or more). Approved lines are for reading, not pasting."""
    ids = story.scene_ids()
    earlier = ids[:ids.index(sc)] if sc in ids else []
    sources = []
    for who, card in story.cards.items():
        for l in card.approved: sources.append((f"{who}'s approved lines", l))
        for l in card.lines: sources.append((f"{who}'s practice lines", l))
    for e in earlier:
        for w, l, n in story.scenes.get(e, []): sources.append((f"scene {e}", l))
    whole = {}
    grams = {}
    for where, l in sources:
        nl = _norm(l)
        if len(nl.split()) >= 5: whole.setdefault(nl, where)
        for g in _shingles(l, k): grams.setdefault(g, where)
    out = []
    for who, line, n in story.scenes.get(sc, []):
        nl = _norm(line)
        hit = whole.get(nl) if len(nl.split()) >= 5 else None
        if not hit:
            hit = next((grams[g] for g in _shingles(line, k) if g in grams), None)
        if hit: out.append({'scene': sc, 'row': n, 'who': who, 'from': hit, 'line': line})
    return out

STOP = set("""the a an and or but of to in on at for with from by is are was were be been it its this that these those he she they
we you i his her their our your them him me my not no yes as so if then than there here what which who when where how all any
some one two must scene line lines brief point points says say said gets get make makes made""".split())

def missing_points(story, sc):
    """Brief points whose key words (names, and words of four letters or more, matched on their first four letters) don't appear in the scene at all. A
    point can be carried without its words, so this is a pointer for the writer to read, not a verdict."""
    b, rows = story.briefs.get(sc), story.scenes.get(sc)
    if not b or rows is None: return []
    text = ' ' + _norm(' '.join(l for _, l, _ in rows) + ' ' + ' '.join(w for w, _, _ in rows)) + ' '
    out = []
    for i, p in enumerate(b['points'], 1):
        keys = [w for w in _norm(p).split() if w not in STOP and (len(w) >= 4 or w.upper() in story.cards)]
        if keys and not any(' ' + w[:4] in text for w in keys):
            out.append({'scene': sc, 'point': i, 'text': p})
    return out
