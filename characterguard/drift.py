"""Find where a character stops sounding like themselves. Each block of about 250 words of a character's lines is checked
against a voice built from the REST of that character's lines (so nothing is trained ahead of time), alongside every other
character in the script. AI-made (Claude), 2026."""
import os, re, math
from .core import Library, tokens, word_count, cosine_distance
from .readers import same_name

HERE = os.path.dirname(os.path.abspath(__file__))
MEASURES = os.path.join(HERE, 'measures.json.gz')
BLOCK = 250          # words per block checked
MIN_VOICE = 1000     # words a character needs (outside the block) before CharacterGuard can judge them
THRESHOLD = 1.83     # flag above this; v0.2.1 set on 7 calibration plays at their 95th percentile (RESULTS.md)
STRONG = 3.02        # strong flag above this; v0.2.1 set on the same plays at their 99.5th percentile (RESULTS.md)
SELF = 1.80          # "unlike their own other lines" score: flag above this; set on the same plays at their 97.5th percentile
SELF_STRONG = 2.25   # --gate stops above this too (99.5th percentile)

# Pronouns and forms of address say who is being talked to or about, not how a character talks: never given as reasons.
NOT_HABITS = {'i', 'me', 'my', 'mine', 'myself', 'you', 'your', 'yours', 'yourself', 'he', 'him', 'his', 'himself', 'she',
              'her', 'hers', 'herself', 'it', 'its', 'we', 'us', 'our', 'ours', 'they', 'them', 'their', 'theirs', 'thou',
              'thee', 'thy', 'ye', 'sir', 'madam', 'ma', 'am', 'lord', 'lady', 'mr', 'mrs', 'miss', 'master', 'mistress'}

def gap(lib, text, who):
    """v0.1's gap (kept for comparison): the cast-standardised distance. It cannot pass 2.0 with two characters."""
    d, _ = lib.distances(text)
    return d[who] - min(v for k, v in d.items() if k != who), d

def block_id(text):
    """A short fingerprint of a block's words, so a flag a writer has reviewed can be accepted and stays accepted until
    those words change."""
    import hashlib
    return hashlib.sha256(' '.join(text.split()).encode('utf-8')).hexdigest()[:12]

def raw_distances(lib, text):
    """Distance from the text to each voice, one dict per space, before any scaling."""
    tk = tokens(text)
    return [{k: cosine_distance(sp.zvec(tk), lib.voices[k]['z'][i]) for k in lib.voices} for i, sp in enumerate(lib.spaces)]

def split_long(rows, size=BLOCK):
    """A speech longer than one block is cut at sentence ends into pieces of about `size` words, each keeping its place."""
    out = []
    for s, line, where in rows:
        if len(line.split()) <= size: out.append((s, line, where)); continue
        parts, cur = [], []
        for sent in re.split(r"(?<=[.!?])\s+", line):
            cur.append(sent)
            if len(' '.join(cur).split()) >= size: parts.append(' '.join(cur)); cur = []
        if cur:
            if parts and len(' '.join(cur).split()) < size * 0.4: parts[-1] += ' ' + ' '.join(cur)
            else: parts.append(' '.join(cur))
        out += [(s, p, where if len(parts) == 1 else f"{where} (part {k + 1} of {len(parts)})") for k, p in enumerate(parts)]
    return out

def blocks_for(rows, who, size=BLOCK):
    """Consecutive lines of one character, cut into blocks of about `size` words (in script order)."""
    out, cur, words = [], [], 0
    for i, (s, line, where) in enumerate(rows):
        if same_name(s) != who: continue
        cur.append(i); words += len(line.split())
        if words >= size: out.append(cur); cur, words = [], 0
    if cur and words >= size * 0.6: out.append(cur)
    return out

def sample_lines(rows, who, skip, prefer=None, n=3):
    """A few of the character's own fuller lines from elsewhere in the script, for the writer to re-read, taken from the
    character's most typical blocks when given (so drifted lines are not quoted as the voice). In tests, a writer
    working from the character's own lines did as well as one following word-count advice, without the forced phrasing."""
    ok = lambda i: same_name(rows[i][0]) == who and i not in skip and 12 <= len(rows[i][1].split()) <= 45
    cand = [rows[i][1] for i in sorted(prefer or ()) if ok(i)] if prefer else []
    if len(cand) < n: cand = [rows[i][1] for i in range(len(rows)) if ok(i)]
    step = max(len(cand) // n, 1)
    return cand[::step][:n]

def analyse(rows, threshold=None, size=BLOCK, min_voice=MIN_VOICE, self_threshold=None):
    threshold = THRESHOLD if threshold is None else threshold
    self_threshold = SELF if self_threshold is None else self_threshold
    rows = split_long(rows, size)
    names = {}
    for s, line, _ in rows: names.setdefault(same_name(s), []).append(line)
    words = {n: sum(len(x.split()) for x in v) for n, v in names.items()}
    judged = [n for n in names if words[n] >= min_voice + size]
    skipped = {n: words[n] for n in names if n not in judged}
    result = {'characters': {}, 'skipped': skipped, 'threshold': threshold, 'self_threshold': self_threshold, 'strong': STRONG,
              'self_strong': SELF_STRONG, 'block_words': size, 'all_blocks': []}
    if len(judged) < 2:
        result['problem'] = (f"CharacterGuard needs at least two characters with about {min_voice + size:,} words of lines each. "
                             f"Found: " + ', '.join(f"{n} {w:,}" for n, w in sorted(words.items(), key=lambda x: -x[1])[:6]) + '.')
        return result
    base = Library(MEASURES); base.voices = {}
    for n in judged: base.add_voice(n, n.title(), ' '.join(names[n]))
    blocks = {who: blocks_for(rows, who, size) for who in judged}
    zs = {}                                                     # each block's own profile, for block-to-block distances
    def measure():
        """Every block's raw distances, with its own voice built from the character's other lines (the block left out)."""
        out = []
        for who in judged:
            for blk in blocks[who]:
                inside = set(blk)
                rest = ' '.join(rows[i][1] for i in range(len(rows)) if same_name(rows[i][0]) == who and i not in inside)
                base.add_voice(who, who.title(), rest)
                text = ' '.join(rows[i][1] for i in blk)
                out.append((who, blk, raw_distances(base, text), base.explain(text, who, top=6, skip=NOT_HABITS, counts=True)))
            for blk in blocks[who]:
                if blk[0] not in zs: zs[blk[0]] = [sp.zvec(tokens(' '.join(rows[i][1] for i in blk))) for sp in base.spaces]
            base.add_voice(who, who.title(), ' '.join(names[who]))
        return out
    def score(seen):
        # one scale per space for the whole script (the spread of every block-to-voice distance), so a score means the
        # same with two characters as with twenty
        sd = []
        for i in range(len(base.spaces)):
            xs = [v for _, _, r, _ in seen for v in r[i].values()]
            m = sum(xs) / len(xs); sd.append(math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs)) or 1e-9)
        out = []
        for who, blk, r, why in seen:
            d = {k: sum(r[i][k] / sd[i] for i in range(len(sd))) / len(sd) for k in r[0]}
            out.append([who, blk, d, why, d[who] - min(v for k, v in d.items() if k != who)])
        # 'unlike their own other lines': how far a block is from the character's OTHER blocks, taken as the median, so a run of drifted
        # blocks (under half the character's lines) cannot become the yardstick; then put against the whole script
        mine = {}
        for x in out: mine.setdefault(x[0], []).append(x[1][0])
        pair = [[] for _ in base.spaces]; med = {}
        for who, firsts in mine.items():
            for a in firsts:
                per_space = []
                for i in range(len(base.spaces)):
                    ds = sorted(cosine_distance(zs[a][i], zs[b][i]) for b in firsts if b != a)
                    pair[i] += ds; per_space.append(ds[len(ds) // 2] if ds else 0.0)
                med[a] = per_space
        psd = []
        for i in range(len(base.spaces)):
            m = sum(pair[i]) / max(len(pair[i]), 1); psd.append(math.sqrt(sum((v - m) ** 2 for v in pair[i]) / max(len(pair[i]), 1)) or 1e-9)
        own = {a: sum(v[i] / psd[i] for i in range(len(psd))) / len(psd) for a, v in med.items()}
        vals = sorted(own.values()); mid = vals[len(vals) // 2]
        mad = sorted(abs(v - mid) for v in vals)[len(vals) // 2] * 1.4826 or 1e-9
        for x in out: x.append((own[x[1][0]] - mid) / mad)
        return out
    scored = score(measure())
    per = {}
    for who, blk, d, why, g, u in scored: per.setdefault(who, []).append((g, blk, d, why, u))
    for who in judged:
        flagged = []; worst = None; checked = len(per.get(who, []))
        typical = {i for b in sorted(per.get(who, []), key=lambda b: b[4])[:3] for i in b[1]}   # most typical blocks
        for g, blk, d, why, u in per.get(who, []):
            if worst is None or g > worst[0]: worst = (g, f"{rows[blk[0]][2]} to {rows[blk[-1]][2]}")
            if g > threshold or u > self_threshold:
                nearest = min((k for k in d if k != who), key=d.get)
                flagged.append({'_text': ' '.join(rows[i][1] for i in blk),
                                'where': f"{rows[blk[0]][2]} to {rows[blk[-1]][2]}", 'first_line': rows[blk[0]][1][:90],
                                'how_far_off': round(g, 2), 'unlike_own_lines': round(u, 2),
                                'kind': 'closer to another character' if g > threshold else 'unlike their own other lines',
                                'strong': g > STRONG or u > SELF_STRONG, 'closest_voice': nearest.title(),
                                'why': why,
                                'their_own_lines': sample_lines(rows, who, set(blk), typical)})
        result['all_blocks'] += [(who.title(), rows[b[1][0]][2], round(b[0], 3), round(b[4], 3)) for b in per.get(who, [])]
        for f in flagged:
            f['id'] = block_id(f['_text']); del f['_text']
        result['characters'][who.title()] = {'words': words[who], 'blocks_checked': checked, 'flagged': flagged,
                                             'most_off': {'where': worst[1], 'how_far_off': round(worst[0], 2)} if worst else None}
    return result
