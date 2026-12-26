"""AI readers for the pilot: kit against lookalike, same situation and writing, both orders. A first screen only.
  python evidence/broad_effect/readers.py ask OUT_DIR STORY_MODEL READER_MODEL
  python evidence/broad_effect/readers.py count OUT_DIR
The reader sees two scenes marked 1 and 2 and nothing else. Answers go to OUT_DIR/STORY_MODEL/readers.READER.jsonl."""
import collections, concurrent.futures as cf, glob, json, math, os, re, statistics as s, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import write_stories as w, measure
ASK = """Two writers were given the same material and each wrote one scene. Read both.

SCENE 1
{a}

SCENE 2
{b}

Answer three questions. For each, choose 1 or 2; you must choose.
KEEP: which one would you rather keep reading?
NATURAL: which one reads more naturally?
SPEAKERS: in which one are the two speakers easier to tell apart by how they talk?
Reply with exactly three lines, such as:
KEEP: 1
NATURAL: 2
SPEAKERS: 1"""
Q = ('KEEP', 'NATURAL', 'SPEAKERS')
w.SYSTEM = 'You are a careful reader of fiction.'

def ask(out, model, reader):
    base = os.path.join(out, model); f = os.path.join(base, f'readers.{reader}.jsonl'); go = w.claude(reader); lock = threading.Lock()
    done = {(r['id'], r['first']) for r in map(json.loads, open(f))} if os.path.exists(f) else set()
    ids = [os.path.basename(p)[:-4] for p in sorted(glob.glob(os.path.join(base, 'kit', 'P*.txt'))) if os.path.exists(p.replace(os.sep + 'kit' + os.sep, os.sep + 'lookalike' + os.sep))]
    def one(job):
        i, first = job
        if job in done: return
        other = 'lookalike' if first == 'kit' else 'kit'
        for _ in range(3):
            try: t, u = go(ASK.format(a=w.read(base, first, i + '.txt'), b=w.read(base, other, i + '.txt')), 0)
            except Exception: continue
            g = {q: re.search(q + r':\s*([12])', t) for q in Q}
            if all(g.values()):
                with lock, open(f, 'a') as h: h.write(json.dumps({'id': i, 'first': first, **{q: first if g[q].group(1) == '1' else other for q in Q}, **u}) + '\n')
                return
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(one, [(i, a) for i in ids for a in ('kit', 'lookalike')]))

def count(out):
    for f in sorted(glob.glob(os.path.join(out, '*', 'readers.*.jsonl'))):
        r = [json.loads(l) for l in open(f)]; print(os.path.relpath(f, out), len(r), 'readings; shown-first chosen for KEEP %.0f%%' % (100 * s.mean(x['KEEP'] == x['first'] for x in r)))
        for q in Q:
            d = collections.defaultdict(list)
            for x in r: d[x['id'][:3]].append(x[q] == 'kit')
            m, lo, hi = measure.t_range([s.mean(v) - 0.5 for v in d.values()])   # per situation, so repeats aren't counted as separate readers
            print('  %-9s kit chosen %.0f%% (95%% range %.0f to %.0f)' % (q, 100 * (m + .5), 100 * (lo + .5), 100 * (hi + .5)))

if __name__ == '__main__': ask(*sys.argv[2:5]) if sys.argv[1] == 'ask' else count(sys.argv[2])
