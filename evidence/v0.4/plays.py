"""Public-domain plays (Project Gutenberg, 1900-1912) for the v0.4 kit's voice tests (C1, V1, S1). Downloads plain text
and pulls out who says what. Proof script only; the kit itself never uses it.
  python evidence/v0.4/plays.py DATA_FOLDER     downloads the plays into DATA_FOLDER (once)"""
import os, re, sys, json, urllib.request

PLAYS = {  # Gutenberg number: (title, year, split). Split set before any test run (PASSLINES_v0.4.md).
    3790: ('Major Barbara', 1905, 'cal'), 3825: ('Pygmalion', 1913, 'test'), 3543: ('Heartbreak House', 1919, 'cal'),
    5070: ("The Doctor's Dilemma", 1906, 'test'), 1240: ('The Playboy of the Western World', 1907, 'cal'),
    3328: ('Man and Superman', 1903, 'test'), 2906: ('The Silver Box', 1906, 'cal'), 2907: ('Joy', 1907, 'test'),
    2908: ('Strife', 1909, 'cal'), 2909: ('The Eldest Son', 1912, 'test'), 2911: ('Justice', 1910, 'cal'),
    2912: ('The Fugitive', 1913, 'test'), 3490: ('The Admirable Crichton', 1902, 'cal'),
}

def fetch(folder):
    os.makedirs(folder, exist_ok=True)
    for n in PLAYS:
        p = os.path.join(folder, f'pg{n}.txt')
        if not os.path.exists(p):
            urllib.request.urlretrieve(f'https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt', p)

NAME = re.compile(r"^((?:(?:MRS|MR|DR|ST|MISS)\.?\s+)?[A-Z][A-Z'’\-]+(?:\s+[A-Z][A-Z'’\-]+){0,3})(?:\s*\.|\s*:|\s*(?=\[)|\s*(?=\()|\s*$)\s*(.*)$", re.S)
NOT_NAMES = {'ACT', 'SCENE', 'END', 'CURTAIN', 'THE', 'A', 'PREFACE', 'NOTE', 'CHAPTER', 'EPILOGUE', 'PROLOGUE', 'FIRST', 'SECOND',
             'THIRD', 'FOURTH', 'FIFTH', 'I', 'II', 'III', 'IV', 'V', 'PERSONS', 'CHARACTERS', 'SHE', 'HE', 'IT', 'THEY', 'ALL'}

def speeches(text):
    """[(speaker, speech)] in play order. Directions in [], () and _ _ are removed."""
    s, e = re.search(r"\*\*\* ?START OF.*?\*\*\*", text), re.search(r"\*\*\* ?END OF", text)
    text = text[s.end() if s else 0:e.start() if e else len(text)].replace('\r', '')
    out = []
    for para in re.split(r"\n\s*\n", text):
        p = para.strip()
        m = NAME.match(p)
        if not m: continue
        who = re.sub(r"\s+", ' ', m.group(1).replace('.', ' ')).strip()
        if who.split()[0] in NOT_NAMES or len(who) < 2: continue
        body = m.group(2)
        body = re.sub(r"\[[^\]]*\]|\([^)]*\)|_[^_]*_", ' ', body)
        body = re.sub(r"[—–-]{1,2}\s*$", '', body)
        body = re.sub(r"\s+", ' ', body).strip(' .—-')
        if len(body.split()) >= 2 and not body.isupper(): out.append((who, body))
    return out

def load(folder, split=None):
    """{title: [(speaker, speech)]} for the plays in `split` ('cal', 'test' or None for all)."""
    out = {}
    for n, (title, year, sp) in PLAYS.items():
        if split and sp != split: continue
        with open(os.path.join(folder, f'pg{n}.txt'), encoding='utf-8-sig', errors='replace') as f:
            out[title] = speeches(f.read())
    return out

def by_character(rows, min_words=0):
    d = {}
    for w, l in rows: d.setdefault(w, []).append(l)
    return {w: ls for w, ls in d.items() if sum(len(l.split()) for l in ls) >= min_words}

if __name__ == '__main__':
    fetch(sys.argv[1])
    for t, rows in load(sys.argv[1]).items():
        c = by_character(rows, 1500)
        print(f"{t}: {len(rows)} speeches; {len(c)} characters with 1,500+ words: {', '.join(sorted(c))}")
