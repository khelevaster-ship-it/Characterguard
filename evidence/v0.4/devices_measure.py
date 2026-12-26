"""Rhetorical-device repetition (owner's reader, 4 Dec): doubled openings, end echoes, tidy realisations."""
import re, glob, sys
def clean(t):
    t = re.sub(r'\s+', ' ', t); return t
def sents(t): return [s for s in re.split(r'(?<=[.!?])\s+', t) if s.strip()]
FW = lambda s: re.findall(r"[a-z']+", s.lower())
REAL = re.compile(r"\b(?:and|then)\s+(?:she|he|they|i)?\s*(?:knew|understood|realised|realized|saw that)\b|\bfound (?:that )?(?:she|he|they|i) (?:did not|didn't|could not|couldn't|was|had)\b|\ball at once\b|\bthen (?:she|he|they|i) could\b", re.I)
def devices(t):
    ss = sents(clean(t)); n_words = len(FW(t)) or 1
    doubled = 0
    for a, b in zip(ss, ss[1:]):
        wa, wb = FW(a), FW(b)
        if len(wa) >= 2 and len(wb) >= 2 and wa[:2] == wb[:2] and wa[0] not in ('the','she','he','it','i','they','and','but','a'): doubled += 1
    echo = sum(1 for s in ss if (lambda w: len(w) >= 5 and w[:2] == w[-2:])(FW(s)))
    real = len(REAL.findall(t))
    per = lambda x: round(x * 1000 / n_words, 2)
    return {'words': n_words, 'doubled': per(doubled), 'echo': per(echo), 'realise': per(real), 'all': per(doubled + echo + real)}
if __name__ == '__main__':
    for f in sys.argv[1:]:
        t = open(f, encoding='utf-8', errors='ignore').read()
        if '*** START' in t: t = t[t.find('*** START'):t.find('*** END')]
        print(f.split('/')[-1], devices(t))
