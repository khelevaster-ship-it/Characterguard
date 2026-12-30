"""First trial of review checks 1 (concession openers) and 4 (trailing action clauses). PASSLINES_v0.6_trial.md.
Needs pandas + pyarrow for the human creative-writing set. Run: python evidence/v0.6/trial_measure.py calib|test EQ_DIR GUT_DIR HAB_DIR"""
import glob, json, os, re, sys
QUOTE = re.compile(r"[“\"]([^”\"]{1,600})[”\"]")
WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")
APPROVE = re.compile(r"^\W*(?:well,?\s+|yes,?\s+|oh,?\s+)?(?:you\s+make\s+a\s+(?:fair|good)\s+point|(?:that'?s\s+a\s+)?(?:fair|good)\s+point|fair\s+enough|that'?s\s+fair|"
                     r"you'?re\s+(?:quite\s+|absolutely\s+|not\s+wrong|right)|you\s+are\s+(?:quite\s+)?right|that'?s\s+true|true|i\s+understand|i\s+hear\s+you|"
                     r"i\s+see\s+your\s+point|point\s+taken|granted|agreed|i\s+appreciate|i\s+get\s+(?:it|that))\b", re.I)
TURN = re.compile(r"\b(?:but|still|yet|though|however)\b", re.I)
NOT_VERB = set("""thing nothing anything something everything morning evening ceiling during according king ring spring string
wing sing sting swing bring cling fling sling thing things building pudding wedding stocking stockings shilling shillings farthing
darling herring lightning awning sibling inkling viking duckling seedling dumpling sterling""".split())
TRAIL = re.compile(r",\s+(?:and\s+)?([a-z]+ing)\b")
TAG = re.compile(r"\b(?:said|says|asked|cried|replied|answered|whispered|shouted|called|added|muttered|murmured|exclaimed)\b(?:\s+\w+){0,2}\s*$", re.I)
def narration(t): return QUOTE.sub(' ', t)
def replies(t): return [q.strip() for q in QUOTE.findall(t) if WORD.search(q)]
def t4(text):
    n = narration(text); w = len(WORD.findall(n))
    hits = [m for m in TRAIL.finditer(n) if m.group(1) not in NOT_VERB and len(m.group(1)) > 4 and not m.group(0).startswith(', and')
            and not TAG.search(n[max(0, m.start() - 30):m.start()])]   # "said I, laughing": a speech tag, set on calibration
    return w, len(hits), [n[max(0, m.start() - 60):m.end() + 30].replace('\n', ' ') for m in hits[:3]]
def t1(text):
    rs = replies(text)
    ap = [r for r in rs if APPROVE.search(r)]
    con = [r for r in ap if TURN.search(r)]
    return len(rs), len(ap), len(con), con[:3]
def eq(eqdir, half):
    out = []
    for f in sorted(glob.glob(os.path.join(eqdir, '*.json'))):
        d = json.load(open(f))
        prompts = sorted({x['prompt'] for x in d})
        for x in d:
            i = prompts.index(x['prompt'])
            if (i % 2 == 0) == (half == 'calib') and x.get('response'):
                out.append(('model:' + x['model'], x['response']))
    return out
def gut(gutdir, half):
    out = []
    for k, f in enumerate(sorted(glob.glob(os.path.join(gutdir, '*.txt')))):
        if (k % 2 == 0) != (half == 'calib'): continue
        t = open(f, encoding='utf-8', errors='ignore').read()
        a, b = t.find('*** START'), t.find('*** END'); t = t[a:b] if a > 0 and b > 0 else t
        t = t.replace('_', ''); ws = t.split(' ')
        pieces = [' '.join(ws[i:i + 1000]) for i in range(len(ws) // 10, len(ws) - 1000, 1000)]
        step = max(1, len(pieces) // 20)
        out += [('gutenberg', p) for p in pieces[::step][:20]]
    return out
def hab(habdir, half):
    import pandas as pd
    d = pd.read_parquet(os.path.join(habdir, ('train' if half == 'calib' else 'test') + '.parquet'))
    d = d[(d.attack == 'none') & (d.language == 'en') & (d.domain == 'creative_writing') & (d.label_text == 'human')]
    return [('human_cw', t) for t in d.text]
def measure(items):
    rows = []
    for src, t in items:
        w, h4, ex4 = t4(t); nr, na, nc, ex1 = t1(t)
        rows.append({'src': src, 'nw': w, 't4': 1000 * h4 / w if w else None, 'ok4': w >= 300, 'ex4': ex4,
                     'nr': nr, 'ap': 100 * na / nr if nr else None, 't1': 100 * nc / nr if nr else None, 'ok1': nr >= 10, 'ex1': ex1})
    return rows
if __name__ == '__main__':
    half, eqdir, gutdir, habdir = sys.argv[1:5]
    rows = measure(eq(eqdir, half) + gut(gutdir, half) + hab(habdir, half))
    json.dump(rows, open(f'/tmp/claude-0/trial_{half}.json', 'w'))
    print(len(rows), 'texts')
