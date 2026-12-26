"""Which part of the kit makes prose choppy? (PASSLINES_broad_effect.md, addition 2.)
  python evidence/broad_effect/short_sentences.py write MODEL PILOT_DIR OUT_DIR     kit with one part taken out, same voice cards as the pilot
  python evidence/broad_effect/short_sentences.py count PILOT_DIR OUT_DIR
  python evidence/broad_effect/short_sentences.py people validation.parquet
"Short" here = narration sentences of four words or fewer, leaving out speech tags ("he said."), which the frozen count wrongly included."""
import concurrent.futures as cf, glob, json, os, random, re, statistics as s, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import measure as m, write_stories as w
CARD = w.GUIDE['kit'][0]
RULES = re.split(r"(?m)^(?=\d+\. )", CARD)          # [0] is the heading
def without(*n): return RULES[0] + ''.join(r for r in RULES[1:] if int(r.split('.')[0]) not in n)
PARTS = {'no_card': None, 'no_voices': CARD, 'no_7': without(7), 'no_12': without(12), 'no_cuts': without(4, 8, 9, 10, 11, 13)}
TAG = re.compile(r"\b(?:said|asked|replied|answered)\b")

def short(t):
    n = [x for p in re.split(r"\n+", t) for x in re.split(r"(?<=[.!?])\s+", m.tm.narration(p)) if m.WORD.search(x) and not TAG.search(x)]
    return 100 * s.mean(len(m.WORD.findall(x)) <= 4 for x in n)

def write(model, pilot, out):
    ask = w.claude(model); base = os.path.join(out, model)
    def one(job):
        arm, p, rep = job; d = os.path.join(base, arm); os.makedirs(d, exist_ok=True); f = os.path.join(d, f"{p['id']}.{rep}.txt")
        if os.path.exists(f): return
        cards = w.read(pilot, model, 'kit', f"{p['id']}.{rep}.sheets.md"); w.GUIDE[arm] = (PARTS[arm] or '', '')
        q = w.scene_prompt(p, arm, cards)
        if arm == 'no_card': q = q.replace("Read this guide first and write to it.\n\nGUIDE\n\n\n", '')
        if arm == 'no_voices': q = q.replace(f"\n\nCHARACTER SHEETS\n{cards}", '')
        for a in (1, 2, 3):
            try:
                t, u = ask(q, 0)
                if len(t.split()) < 300: raise RuntimeError('short')
                open(f, 'w', encoding='utf-8').write(t); return
            except Exception as e: print(arm, p['id'], str(e)[:150], file=sys.stderr); time.sleep(20 * a)
    packets = json.load(open(os.path.join(w.HERE, 'packets.json'), encoding='utf-8'))
    with cf.ThreadPoolExecutor(8) as ex: list(ex.map(one, [(a, p, r) for r in w.REPEATS for p in packets for a in PARTS]))

def by_situation(d):
    r = {}
    for f in glob.glob(os.path.join(d, 'P*.txt')): r.setdefault(os.path.basename(f)[:3], []).append(short(open(f, encoding='utf-8').read()))
    return {k: s.mean(v) for k, v in r.items()}

def count(pilot, out):
    diffs = {}
    for md in sorted(glob.glob(os.path.join(pilot, 'claude*'))):
        name = os.path.basename(md); D = {a: by_situation(os.path.join(md, a)) for a in ('plain', 'lookalike', 'kit')}
        if os.path.isdir(os.path.join(out, name)): D.update({a: by_situation(os.path.join(out, name, a)) for a in PARTS})
        print(name, {a: round(s.mean(v.values()), 1) for a, v in D.items() if v})
        for a, v in D.items():
            if a != 'kit' and v: diffs.setdefault(a, {})[name] = {q: D['kit'][q] - v[q] for q in v if q in D['kit']}
    print('\nkit minus each version, points (95% range), shuffling test; the older two models, then averaged')
    for a, by in diffs.items():
        old = {n: v for n, v in by.items() if n in ('claude-haiku-4-5', 'claude-sonnet-4-6')}
        both = [s.mean(v[q] for v in old.values()) for q in sorted(set.intersection(*map(set, old.values())))]
        print('  %-10s' % a, *('%+.1f (%.1f to %.1f)' % m.t_range(list(v.values())) for v in old.values()), '| both %+.1f (%.1f to %.1f)' % m.t_range(both), 'p %.4f' % m.shuffle_p(both))

def people(f):
    import pandas as pd
    d = pd.read_parquet(f); random.seed(2412); r = []
    for i in random.sample(range(len(d)), 4000):
        t = m.clean(d.story.iloc[i])
        if 400 <= len(t.split()) <= 2000 and (x := m.feats(t)): r.append((x['dialogue_pct'], short(t)))
    q = [b for a, b in r if 25 <= a <= 45]
    print('people: %.1f%% (%d stories); with 25 to 45%% dialogue, like ours: %.1f%% (%d)' % (s.mean(b for _, b in r), len(r), s.mean(q), len(q)))

if __name__ == '__main__': {'write': write, 'count': count, 'people': people}[sys.argv[1]](*sys.argv[2:])
