"""
core.py - the maths, in plain Python (no packages needed).

A voice is described two ways: how often it uses each of the library's most common
words (and punctuation), and how often it uses each common 4-letter pattern (which
still says something about short samples). Each is turned into z-scores against the
whole library and compared with Cosine Delta (Smith & Aldridge 2011). The two
distances are put on the same scale and averaged.
"""
import gzip, json, math, re

TOKEN = re.compile(r"[a-z]+(?:'[a-z]+)?|[.,;:!?—]")

def tokens(text):
    """Lower-case words plus the punctuation that marks rhythm."""
    t = text.lower().replace('’', "'").replace('‘', "'")
    t = re.sub(r"\.\s?\.\s?\.|…", '.', t)                     # an ellipsis, typed any way, is one mark
    t = re.sub(r"--+|[–―‒]|(?<=\s)-(?=\s)", '—', t)           # every way of typing a dash is one dash
    return TOKEN.findall(t)

def word_count(tk):
    return sum(1 for x in tk if x[0].isalpha())

def grams(tk, k=4):
    s = ' ' + ' '.join(tk) + ' '
    return [s[i:i + k] for i in range(len(s) - k + 1)]

# ---------- pulling speech out of a book ----------

def book_body(t):
    """Strip the Project Gutenberg header and licence, if present."""
    s = re.search(r"\*\*\* ?START OF.*?\*\*\*", t); e = re.search(r"\*\*\* ?END OF", t)
    return t[s.end() if s else 0:e.start() if e else len(t)]

SINGLE = re.compile(r"(?:(?<=^)|(?<=[\s(\[]))['‘](?=[A-Za-z])(.*?[.,!?;:\-—])['’](?![A-Za-z])", re.S)

def speech_from_book(t):
    """The words inside quotation marks: curly, straight or single, whichever the edition uses."""
    t = book_body(t).replace('\r', '')
    paras = re.split(r"\n\s*\n", t)
    marks = {'curly': t.count('“'), 'straight': t.count('"'), 'single': len(SINGLE.findall(t))}
    mode = max(marks, key=marks.get)
    if mode == 'curly': out = re.findall(r"“([^”]*)”", t)
    elif mode == 'straight': out = [x for p in paras for x in p.split('"')[1::2]]
    else: out = [x for p in paras for x in SINGLE.findall(p)]
    return "\n".join(x for x in out if len(x.split()) <= 1000)

# ---------- the library ----------

PRONOUNS = set('i me my mine myself you your yours yourself he him his himself she her hers herself it its we us our they them their'.split())

class Space:
    def __init__(self, d):
        self.kind, self.features = d['kind'], d['features']
        self.mean, self.sd = d['mean'], d['sd']
        self.index = {f: i for i, f in enumerate(self.features)}

    def counts(self, tk):
        c = {}
        for x in (tk if self.kind == 'word' else grams(tk)):
            if x in self.index: c[x] = c.get(x, 0) + 1
        return c

    def zvec(self, tk):
        n = len(tk) if self.kind == 'word' else max(len(' '.join(tk)) - 2, 1)
        c = self.counts(tk); n = max(n, 1)
        return [((c.get(f, 0) / n * 1000) - m) / s for f, m, s in zip(self.features, self.mean, self.sd)]

def cosine_distance(a, b):
    dot = na = nb = 0.0
    for x, y in zip(a, b): dot += x * y; na += x * x; nb += y * y
    return 1 - dot / (math.sqrt(na * nb) or 1e-12)

class Library:
    """Voices, the shared feature lists, and the confidence model."""

    def __init__(self, path):
        op = gzip.open if path.endswith('.gz') else open
        with op(path, 'rt', encoding='utf-8') as f: d = json.load(f)
        self.path, self.data = path, d
        self.spaces = [Space(s) for s in d['spaces']]
        self.voices = d['voices']          # key -> {"name", "source", "words", "z": [[...], [...]]}
        self.calibration = d.get('calibration')

    def save(self, path=None):
        path = path or self.path
        op = gzip.open if path.endswith('.gz') else open
        with op(path, 'wt', encoding='utf-8') as f: json.dump(self.data, f, separators=(',', ':'))

    def add_voice(self, key, name, text, source='', meaning=False):
        """Bring your own voice: build a profile from any writing you own. meaning=True also stores a meaning
        profile for the optional hybrid (see meaning.py)."""
        tk = tokens(text)
        self.voices[key] = {'name': name, 'source': source, 'words': word_count(tk),
                            'z': [[round(x, 3) for x in sp.zvec(tk)] for sp in self.spaces]}
        if meaning:
            from . import meaning as M
            self.voices[key]['emb'] = [round(x, 5) for x in M.embed(text)]
        return self.voices[key]['words']

    meaning = False     # set True to blend in the optional meaning model (only when every voice compared has one)

    def distances(self, text, pool=None):
        """Distance from the text to each voice in the pool, both spaces on one scale."""
        tk = tokens(text) if isinstance(text, str) else text
        keys = [k for k in (pool or self.voices) if k in self.voices]
        total = {k: 0.0 for k in keys}
        for i, sp in enumerate(self.spaces):
            z = sp.zvec(tk)
            d = {k: cosine_distance(z, self.voices[k]['z'][i]) for k in keys}
            m = sum(d.values()) / len(d); s = math.sqrt(sum((x - m) ** 2 for x in d.values()) / len(d)) or 1e-9
            for k in keys: total[k] += (d[k] - m) / s / len(self.spaces)
        if self.meaning and len(keys) > 1 and all('emb' in self.voices[k] for k in keys):
            from . import meaning as M      # style and meaning count half each, both on the cast's own scale
            md = M.distances(text if isinstance(text, str) else ' '.join(tk), {k: self.voices[k]['emb'] for k in keys})
            m = sum(total.values()) / len(total); s = math.sqrt(sum((x - m) ** 2 for x in total.values()) / len(total)) or 1e-9
            total = {k: 0.5 * (total[k] - m) / s + 0.5 * md[k] for k in keys}
        return total, word_count(tk)

    def check(self, text, target, pool=None):
        """How well does this text fit the target voice? Rank, closeness and a calibrated confidence."""
        pool = list(pool or self.voices)
        if target not in pool: pool.append(target)
        d, n = self.distances(text, pool)
        order = sorted(d, key=d.get)
        rank = order.index(target) + 1
        nearest = [(k, round(d[k], 2)) for k in order[:3]]
        return {'target': target, 'words': n, 'rank': rank, 'of': len(order),
                'closeness': round(-d[target], 2),      # standard deviations closer than the average voice
                'match_probability': self.confidence(d, target, n),
                'share': self.share(d, target, n),
                'reliability': 'LOW' if n < 250 else ('FAIR' if n < 1000 else 'GOOD'),
                'nearest': nearest}

    def explain(self, text, target, top=6, skip=(), counts=False):
        """Plain-word reasons a text sits away from a voice: the common words and marks it uses far more or
        less often than the voice does. Only words common enough to judge at this length are listed."""
        tk = tokens(text) if isinstance(text, str) else text
        sp = self.spaces[0]; n = max(len(tk), 1); c = sp.counts(tk); vz = self.voices[target]['z'][0]; out = []
        for i, f in enumerate(sp.features[:200]):              # the most common words and marks: habits, not topics
            mine = c.get(f, 0) / n * 1000; theirs = max(vz[i] * sp.sd[i] + sp.mean[i], 0)
            expect = theirs * n / 1000
            if max(mine * n / 1000, expect) < 3 or f in skip: continue   # too rare in this much text to say
            gap = (c.get(f, 0) - expect) / math.sqrt(expect + 1)  # how surprising the count is for this voice
            out.append((abs(gap), f, mine, theirs))
        out.sort(reverse=True); name = self.voices[target]['name'].split(',')[0]
        def say(f): return {'.': 'full stops', ',': 'commas', ';': 'semicolons', ':': 'colons', '!': 'exclamations',
                            '?': 'questions', '—': 'dashes'}.get(f, f"'{f}'")
        if counts:
            return [f"uses {say(f)} {'more' if mine > theirs else 'less'} often than {name}: {round(mine * n / 1000)} here, "
                    f"about {theirs * n / 1000:.1f} expected from their other lines" for _, f, mine, theirs in out[:top]]
        return [f"uses {say(f)} {'more' if mine > theirs else 'less'} often than {name} "
                f"({mine:.1f} vs {theirs:.1f} per 1,000 words and marks)" for _, f, mine, theirs in out[:top]]

    def coach(self, text, target, pool=None, top=5):
        """What to change, biggest win first. For each habit where the text differs from the voice, try the change
        (add or drop that many uses) and measure how far the text would move toward the target. Returns plain
        instructions with the expected gain in rank-scale units (standard deviations closer than the average voice)."""
        tk = tokens(text) if isinstance(text, str) else list(text)
        pool = list(pool or self.voices)
        if target not in pool: pool.append(target)
        base, n = self.distances(tk, pool)
        sp = self.spaces[0]; c = sp.counts(tk); vz = self.voices[target]['z'][0]; cands = []
        for i, f in enumerate(sp.features[:200]):
            theirs = max(vz[i] * sp.sd[i] + sp.mean[i], 0); expect = theirs * n / 1000; have = c.get(f, 0)
            if max(have, expect) < 3: continue
            gap = (have - expect) / math.sqrt(expect + 1)
            if abs(gap) >= 1: cands.append((abs(gap), f, have, expect))
        cands.sort(reverse=True); out = []
        for _, f, have, expect in cands[:12]:
            k = round(expect - have)
            if k == 0: continue
            if k > 0: trial = tk + [f] * k
            else:
                trial, drop = [], -k
                for t in tk:
                    if t == f and drop: drop -= 1; continue
                    trial.append(t)
            d, _ = self.distances(trial, pool)
            gain = base[target] - d[target]
            if gain <= 0.01: continue
            out.append({'feature': f, 'change': k, 'gain': round(gain, 2), 'have': have, 'voice_would': round(expect, 1)})
        out.sort(key=lambda x: -x['gain'])
        name = self.voices[target]['name'].split(',')[0]
        def say(f, k):
            marks = {'.': 'full stops (shorter sentences)' if k > 0 else 'full stops (join some sentences)',
                     ',': 'commas', ';': 'semicolons', ':': 'colons', '!': 'exclamations', '?': 'questions', '—': 'dashes'}
            return marks.get(f, f"'{f}'")
        for x in out[:top]:
            verb = 'use more' if x['change'] > 0 else 'use fewer'
            x['say'] = (f"{verb} {say(x['feature'], x['change'])}: about {abs(x['change'])} {'more' if x['change'] > 0 else 'fewer'} "
                        f"in this text ({x['have']} now; {name} would use about {x['voice_would']:g}). "
                        f"Moves it {x['gain']:.2f} closer" + (" (pronouns depend on who is in the scene)" if x['feature'] in PRONOUNS else ""))
        return out[:top]

    def overcut(self, text, target, top=3):
        """Common words the text has almost dropped (a quarter or less of what the voice would use, where the voice
        would use 4 or more). A guard for the loop: in tests, writers given 'use fewer' advice cut some words to zero."""
        tk = tokens(text) if isinstance(text, str) else list(text); n = word_count(tk)
        sp = self.spaces[0]; c = sp.counts(tk); vz = self.voices[target]['z'][0]; out = []
        for i, f in enumerate(sp.features[:60]):
            if not f[:1].isalpha() or f in PRONOUNS: continue
            expect = max(vz[i] * sp.sd[i] + sp.mean[i], 0) * n / 1000; have = c.get(f, 0)
            if expect >= 4 and have <= expect / 4: out.append((expect - have, f, have, expect))
        out.sort(reverse=True); name = self.voices[target]['name'].split(',')[0]
        return [f"'{f}' is down to {h} (where {name} would use about {e:.0f}): it may have been cut too far" for _, f, h, e in out[:top]]

    def confidence(self, d, target, n):
        """Chance the text really is in this voice, learnt from the library's own benchmark on unseen books
        (with a fair 50/50 starting guess). It looks at how far the target is ahead of, or behind, the best other voice."""
        c = self.calibration
        if not c or len(d) < 2: return 0.5
        g = d[target] - min(v for k, v in d.items() if k != target)
        l = math.log(max(n, 1)); x = [1.0, g, l, g * l, math.log(len(d))]
        s = sum(a * b for a, b in zip(c['coef'], x))
        return round(1 / (1 + math.exp(-s)), 2)

    def share(self, d, target, n):
        """Of the voices compared, the chance it is this one rather than another. The shares add up to 100%, so close
        look-alikes split it (match_probability alone can give 90%+ to several neighbours at once). Fitted on unseen books."""
        c = self.calibration or {}
        if 'share' not in c or len(d) < 2: return None
        b = math.exp(c['share'][0] + c['share'][1] * math.log(max(n, 1))); m = min(d.values())
        e = {k: math.exp(-b * (v - m)) for k, v in d.items()}
        return round(e[target] / sum(e.values()), 2)


def verdict(r):
    """ON VOICE only when the text fits the voice AND no other voice compared fits better."""
    p = r['match_probability']
    if p >= .7: return 'ON VOICE' if r['rank'] == 1 else 'NEAR VOICE'
    return 'UNSURE' if p >= .3 else 'OFF VOICE'
