"""The phrase list (kit step 8): words that writing AIs over-use, in rule groups, plus the echo check (phrases several
characters share). A group is switched on only if modern human text uses it at most once per 1,000 words (line G1,
evidence/RESULTS_v0.4.md). Hits are listed with their lines; there is never a score.

The word groups are copied from slop-guard by Eric W. Tramel (https://github.com/eric-tramel/slop-guard,
src/slop_guard/rules/word/slop_word.py), MIT licence, Copyright (c) 2026 Eric W. Tramel; the notice is in CREDITS.md.
Only the word lists are copied; slop-guard's 0-100 score is not used. The 'body' group is our own (CRAFT.md item 4).
AI-made (Claude), 2026."""
import re
from .story import speech, narration

GROUPS = {
    'hype adjectives': ("crucial groundbreaking pivotal paramount seamless holistic multifaceted meticulous profound comprehensive "
                        "invaluable notable noteworthy game-changing revolutionary pioneering visionary formidable quintessential "
                        "unparalleled stunning breathtaking captivating nestled robust innovative cutting-edge impactful foundational "
                        "actionable collaborative societal impeccable stylistic").split(),
    'stock verbs': ("delve delves delved delving embark embrace elevate foster harness unleash unlock orchestrate streamline "
                    "transcend navigate underscore showcase leverage ensuring highlighting emphasizing reflecting reshape").split(),
    'stock nouns': ("landscape tapestry journey paradigm testament trajectory nexus symphony spectrum odyssey pinnacle realm "
                    "intricacies ecosystem authenticity narrative perseverance").split(),
    'hedges': "significantly interestingly remarkably surprisingly fascinatingly subtly".split(),
    'body': [r"breath (?:she|he|they|i) didn't know", r"let out a breath", r"(?:jaw|fists?) clench(?:ed|ing)", r"heart (?:pounded|hammered|raced)",
             r"stomach (?:twisted|churned|dropped)", r"chest tight(?:ened)?", r"throat tight(?:ened)?", r"a shiver ran", r"swallowed hard"],
}
# Switched on after G1 (RESULTS_v0.4.md): groups modern human text uses at most once per 1,000 words.
ON = {'hype adjectives': True, 'stock verbs': True, 'stock nouns': True, 'hedges': True, 'body': True}

_RE = {g: re.compile(r"\b(?:" + '|'.join(w if g == 'body' else re.escape(w) for w in ws) + r")\b", re.I) for g, ws in GROUPS.items()}

def find(text, groups=None):
    """[(group, matched words)] for one text."""
    out = []
    for g, rx in _RE.items():
        if (groups is None and ON.get(g)) or (groups and g in groups):
            out += [(g, m.group(0)) for m in rx.finditer(text)]
    return out

def scene_hits(rows):
    """Phrase-list hits in a scene: [{'row', 'who', 'group', 'words', 'line'}], speech and narration alike."""
    out = []
    for who, line, n in rows:
        for g, w in find(line):
            out.append({'row': n, 'who': who, 'group': g, 'words': w, 'line': line})
    return out

FUNCTION = set("""a an the and or but so if of to in on at for with from by as is are was were be been am i you he she it we they me
him her us them my your his its our their this that these those there here not no do does did have has had will would can
could shall should may might must just then than too very what who when where why how all any some one up down out off over
""".split())

def echoes(story, n=3, min_chars=3, scenes=None):
    """Phrases of n+ words said by at least `min_chars` different characters (2 if the cast has 3 or fewer main
    characters), skipping phrases made only of small words. [{'phrase', 'who': [...], 'where': [scene...]}]"""
    seen = {}
    ids = scenes or story.scene_ids()
    for sc in ids:
        for who, line, _ in speech(story.scenes.get(sc, [])):
            w = re.findall(r"[a-z']+", line.lower().replace('’', "'"))
            for i in range(len(w) - n + 1):
                g = w[i:i + n]
                if all(x in FUNCTION for x in g): continue
                d = seen.setdefault(' '.join(g), {'who': set(), 'where': set()})
                d['who'].add(who); d['where'].add(sc)
    mains = [c for c in story.cards.values() if not c.minor]
    need = 2 if len(mains) <= 3 else min_chars
    return sorted(({'phrase': p, 'who': sorted(d['who']), 'where': sorted(d['where'])} for p, d in seen.items() if len(d['who']) >= need),
                  key=lambda x: (-len(x['who']), x['phrase']))

def habits_by_speaker(rows):
    """AI habits per speaker in a scene, narration kept apart: {who: [hits]} (only speakers with a hit)."""
    from . import habits
    out = {}
    for who, line, n in rows:
        for h in habits.find(line):
            out.setdefault(who, []).append(dict(h, row=n))
    return out
