"""Counts for the broad-effect pilot (PASSLINES_broad_effect.md). Frozen before any pilot story was written.
  python evidence/broad_effect/measure.py people validation.parquet      people's levels (euclaise/writingprompts)
  python evidence/broad_effect/measure.py score OUT_DIR                  stories at OUT_DIR/MODEL/ARM/PNN.R.txt"""
import collections, glob, json, math, os, random, re, statistics as s, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, 'evidence', 'v0.6'), ROOT]
import trial_measure as tm
from characterguard import phrases
WORD = tm.WORD
NOM = re.compile(r"\b[a-z]{3,}(?:tion|tions|ment|ments|ness|nesses|ity|ities)\b", re.I)
PLAIN_NOUNS = set("""moment moments city cities question questions station stations mention attention position nation nations business
witness ment apartment apartments basement cement comment pity mentions section sections""".split())   # everyday words, not heavy nouns
W3 = r"(?:[\w'’-]+ ){0,2}[\w'’-]+"
RX = {'compare': re.compile(r"\b(?:like an?|like the|as if|as though)\b", re.I),
      'soften': re.compile(r"\b(?:almost|barely|nearly|slightly|somewhat|faintly|seemed)\b", re.I),
      'threes': re.compile(r"\b" + W3 + ", " + W3 + r", (?:and|or) [\w'’-]+"),
      'thought': re.compile(r"\b(?:thought|remember\w*|wonder\w*|wish\w*|wanted|knew|believed|hoped|decided|imagined|suppose\w*|reali[sz]\w*)\b", re.I),
      'contrast': re.compile(r"\b(?:not|n't|n’t|isn't|wasn't)\b[^.!?;]{1,60}[,;.—–-]+\s*(?:but|it was|it's|it’s|just)\b", re.I)}
SENSE = re.compile(r"\b(?:smell\w*|scent\w*|light|air|rain|wind|sun|sky|cold|warm|hum\w*|dust|smoke|dark\w*|silence|sound|fog|mist|snow|heat)\b", re.I)
MAIN = ('nouns', 'compare', 'soften')
MIN_NARRATION = 200

def feats(t):
    n = tm.narration(t); w = len(WORD.findall(n)); total = len(WORD.findall(t))
    if w < MIN_NARRATION: return None
    k = 1000 / w; f = {a: len(rx.findall(n)) * k for a, rx in RX.items()}
    f['nouns'] = sum(m.group(0).lower() not in PLAIN_NOUNS for m in NOM.finditer(n)) * k
    f['trailing'] = tm.t4(t)[1] * k
    sl = [len(WORD.findall(x)) for x in re.split(r"(?<=[.!?])\s+", n) if WORD.search(x)]
    f['short_sentences_pct'] = 100 * sum(x <= 4 for x in sl) / len(sl)
    f['sense_opening'] = len(SENSE.findall(' '.join(t.split()[:60])))
    f['phrase_list'] = 1000 * len(phrases.find(t)) / total
    f['dialogue_pct'] = 100 * (total - w) / total; f['words'] = total
    return f

def clean(t):
    t = re.sub(r"\s*<newline>\s*", "\n", t).replace("``", '"').replace("''", '"')
    return re.sub(r"\s+(n't|'s|'re|'ve|'ll|'d|'m)\b", r"\1", re.sub(r"\s+([,.!?;:])", r"\1", t))

def people(f):
    import pandas as pd
    d = pd.read_parquet(f); random.seed(2412); r = []
    for i in random.sample(range(len(d)), 4000):
        t = clean(d.story.iloc[i])
        if 400 <= len(t.split()) <= 2000:
            x = feats(t)
            if x: r.append(x)
    out = {k: round(s.mean(x[k] for x in r), 3) for k in r[0]}; out['stories'] = len(r)
    json.dump(out, open(os.path.join(HERE, 'people.json'), 'w'), indent=1); print(out)

def t_range(v):
    """Mean and 95% range of per-situation differences (t, n-1)."""
    n = len(v); m = s.mean(v); se = s.stdev(v) / math.sqrt(n)
    t = {27: 2.052, 26: 2.056, 25: 2.060, 24: 2.064}.get(n - 1, 2.1); return m, m - t * se, m + t * se

def shuffle_p(v, seed=1):
    r = random.Random(seed); m = abs(s.mean(v))
    return (1 + sum(abs(s.mean(x * r.choice((-1, 1)) for x in v)) >= m - 1e-12 for _ in range(10000))) / 10001

def score(out):
    P = json.load(open(os.path.join(HERE, 'people.json'))); res = {}; pooled = collections.defaultdict(dict)
    for md in sorted(glob.glob(os.path.join(out, '*'))):
        if not os.path.isdir(md): continue
        D = collections.defaultdict(lambda: collections.defaultdict(list)); lost = collections.Counter()
        for f in sorted(glob.glob(os.path.join(md, '*', 'P*.txt'))):
            arm, sit = f.split(os.sep)[-2], os.path.basename(f)[:3]; x = feats(open(f, encoding='utf-8').read())
            if x: D[arm][sit].append(x)
            else: lost[arm] += 1
        name = os.path.basename(md); mean = lambda a, k: s.mean(x[k] for v in D[a].values() for x in v)
        r = res[name] = {'too_little_narration': dict(lost), 'n': {a: sum(map(len, v.values())) for a, v in D.items()},
                         'means': {a: {k: round(mean(a, k), 2) for k in P if k != 'stories'} for a in D}}
        gap = {k: mean('plain', k) - P[k] for k in MAIN}
        live = [k for k in MAIN if gap[k] >= 0.25 * P[k]]; r['habits_with_a_gap'] = live
        if len(live) < 2 or not {'lookalike', 'kit'} <= set(D): continue
        idx = lambda x: s.mean((x[k] - P[k]) / gap[k] for k in live)
        S = {a: {q: s.mean(map(idx, v)) for q, v in D[a].items()} for a in D}
        r['gap_left'] = {a: round(s.mean(S[a].values()), 2) for a in S}
        r['past_people'] = {a: [k for k in live if mean(a, k) < 0.75 * P[k]] for a in D}
        for a, b in (('lookalike', 'kit'), ('plain', 'kit'), ('plain', 'lookalike')):
            v = [S[a][q] - S[b][q] for q in sorted(S[a]) if q in S[b]]
            r[f'{b} closes, against {a}'] = [round(x, 2) for x in t_range(v)] + [round(shuffle_p(v), 4)]
            if (a, b) == ('lookalike', 'kit'): pooled['claude' if name.startswith('claude') else 'small'][name] = {q: S[a][q] - S[b][q] for q in S[a] if q in S[b]}
    for fam, m in pooled.items():
        qs = sorted(set.intersection(*(set(v) for v in m.values()))); v = [s.mean(x[q] for x in m.values()) for q in qs]
        res['FAMILY ' + fam] = {'models': list(m), 'kit closes, against lookalike': [round(x, 2) for x in t_range(v)] + [round(shuffle_p(v), 4)]}
    json.dump(res, open(os.path.join(out, 'scores.json'), 'w'), indent=1); print(json.dumps(res, indent=1))

if __name__ == '__main__': {'people': people, 'score': score}[sys.argv[1]](sys.argv[2])
