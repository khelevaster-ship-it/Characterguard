"""Look-back at T4 after the v0.6 trial (24 Dec 2026). Changes no verdict and no line; every number here is post hoc.
  python evidence/v0.6/recheck.py books GUT_DIR          T4 per Gutenberg book
  python evidence/v0.6/recheck.py humans HAB_DIR         where the "human creative writing" set really comes from
  python evidence/v0.6/recheck.py wp validation.parquet  T4 on modern amateur stories (euclaise/writingprompts, Hugging Face)"""
import glob, os, random, re, statistics as s, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trial_measure as tm
LINE = 7.7   # the frozen v0.6 flag line

def books(d):
    for k, f in enumerate(sorted(glob.glob(os.path.join(d, '*.txt')))):
        raw = open(f, encoding='utf-8', errors='ignore').read()
        name = [m.group(1).strip() if m else '?' for m in (re.search(r'Title:\s*(.+)', raw), re.search(r'Author:\s*(.+)', raw))]
        a, b = raw.find('*** START'), raw.find('*** END')
        ws = (raw[a:b] if a > 0 and b > 0 else raw).replace('_', '').split(' ')
        ps = [' '.join(ws[i:i + 1000]) for i in range(len(ws) // 10, len(ws) - 1000, 1000)]
        r = [x for x in (tm.t4(p) for p in ps[::max(1, len(ps) // 20)][:20]) if x[0] >= 300]
        print('calib' if k % 2 == 0 else 'test ', *name, '| pieces', len(r), '| rate %.1f' % (1000 * sum(x[1] for x in r) / sum(x[0] for x in r)),
              '| over the line', sum(1000 * x[1] / x[0] > LINE for x in r))

def humans(d):
    import pandas as pd
    for half in ('train', 'test'):
        x = pd.read_parquet(os.path.join(d, half + '.parquet'))
        x = x[(x.attack == 'none') & (x.language == 'en') & (x.domain == 'creative_writing') & (x.label_text == 'human')]
        print(half, len(x), 'texts;', x.source.str.contains('Gutenberg').sum(), 'are Project Gutenberg books (PG-19)')

def clean(t):
    t = re.sub(r"\s*<newline>\s*", "\n", t).replace("``", '"').replace("''", '"')
    return re.sub(r"\s+(n't|'s|'re|'ve|'ll|'d|'m)\b", r"\1", re.sub(r"\s+([,.!?;:])", r"\1", t))

def wp(f):
    import pandas as pd
    d = pd.read_parquet(f); random.seed(2412)
    r = []
    for i in random.sample(range(len(d)), 4000):
        t = clean(d.story.iloc[i])
        if 400 <= len(t.split()) <= 2000:
            w, h, _ = tm.t4(t)
            if w >= 300: r.append(1000 * h / w)
    q = sorted(r)
    print(len(r), 'stories; mean %.1f, middle %.1f, 95th percentile %.1f; over the line %.1f%%' % (
        s.mean(r), s.median(r), q[int(.95 * len(q))], 100 * sum(x > LINE for x in r) / len(r)))

if __name__ == '__main__': {'books': books, 'humans': humans, 'wp': wp}[sys.argv[1]](sys.argv[2])
