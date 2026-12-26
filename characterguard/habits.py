"""CharacterGuard AI habits check (optional, v0.3).

Finds two habits that writing AIs lean on and that matching a character's word choice does not remove:
  1. antithesis: a negated statement corrected straight away ("it's not X, it's Y", "doesn't X, it just Y",
     "not only X but Y", "isn't about X. It's about Y.", "less X, more Y", "X, not Y.");
  2. evenness: paragraphs (and sentences) of nearly the same length;
  3. a note only (it failed its test): tease-then-reveal, "What really gave them away was rhythm." (find_reveals).
People use both too. A flag means "leans on the habit more than 95% of the human texts we measured", never "an AI wrote
this". Not an AI detector. Flag lines and results: evidence/PASSLINES_v0.3.md and evidence/RESULTS_v0.3.md.

  python -m characterguard.habits FILE        check one text (a draft, a generated line); '-' reads what is typed/piped
  python -m characterguard SCRIPT --ai-habits add the check, per character, to the voice report

In code (for lines generated live): habits.find(text) lists each hit; habits.check(text) gives counts and flags;
habits.unlike_own(new_text, own_text) says whether a new line uses the habit more than the character's own lines do.
AI-made (Claude), 2026."""
import re, statistics, sys

# Flag lines, set on the calibration split only (evidence/RESULTS_v0.3.md). Higher rate / lower evenness = more AI-like.
ANTITHESIS_RATE = 3.0     # hits per 1,000 words: 95th percentile of human texts (calibration)
PARA_EVEN = 0.288         # paragraph-length spread (std/mean): 5th percentile of human texts with 3+ paragraphs; 0 = off
SENT_EVEN = 0.315         # sentence-length spread (std/mean): 5th percentile of human texts with 5+ sentences; 0 = off
MIN_WORDS = 150           # below this a rate means little; hits are still listed

_A = "(?:'|’)"                                     # straight or curly apostrophe
NOAPOS = r"(?:isnt|wasnt|arent|werent|doesnt|didnt|dont|wont|cant|couldnt|shouldnt|wouldnt|hasnt|havent|hadnt|aint)"
NEG_AUX = rf"(?:\b\w+n{_A}t\b|\b{NOAPOS}\b|\bnot\b|\bnever\b|\bno longer\b)"
COPULA_NEG = (rf"(?:\b(?:is|was|are|were|it{_A}s|that{_A}s|he{_A}s|she{_A}s|they{_A}re|we{_A}re|you{_A}re|i{_A}m)\s+not\b"
              rf"|\b(?:isn|wasn|aren|weren){_A}?t\b|\b(?:doesn|didn|don){_A}t\b|\bnot\s+(?:about|just|only|merely|simply|because)\b)")
SUBJ = rf"(?:it|that|this|they|he|she|we|you|i|there)(?:{_A}(?:s|re|m|ll|d|ve))?"
CORRECT = (rf"(?:it{_A}?s|it is|it was|that{_A}?s|that is|this is|they{_A}?re|they are|he{_A}s|she{_A}s|we{_A}re|you{_A}?re"
           rf"|i{_A}m|it just|it simply|it only|they just|it{_A}s just|just|rather|instead)\b")

PATTERNS = [
    # "It wasn't the AI stuff, it's that ..." / "doesn't replace X, it just ..." (negation, then a comma-led correction)
    ('not X, it is Y', re.compile(rf"{NEG_AUX}[^.!?;:,—–]{{1,80}}?(?:,|;|:|\s[—–-]+)\s*{CORRECT}", re.I)),
    # "not only X but (also) Y", "not just X but Y"
    ('not only X but Y', re.compile(r"\bnot\s+(?:only|just|merely|simply)\b[^.!?;]{1,80}?\bbut\b", re.I)),
    # "not because X, but because Y"
    ('not because X but because Y', re.compile(r"\bnot\s+because\b[^.!?;]{1,80}?\bbut\s+because\b", re.I)),
    # "not X but Y" with bare 'not' and a short X, where 'but' is not followed by a new clause ("not perfect, but it works")
    ('not X but Y', re.compile(rf"\bnot\s+(?!only\b|just\b|merely\b|simply\b|because\b)(?:\w+[\s,]+){{0,5}}?\w+,?\s+but\s+(?!{SUBJ}\b)(?!also\b)\w", re.I)),
    # "less about X, more about Y"
    ('less X, more Y', re.compile(r"\bless\s+(?:\w+\s+){0,4}?\w+,?\s+(?:and\s+|but\s+)?more\b", re.I)),
    # "a feature, not a bug." (contrast tail at the end of a sentence)
    ('X, not Y', re.compile(r"\b(?!(?:no|yes|oh|ah|well|why|or|and|but|if|sir|now|then|perhaps|maybe)\b)\w+,\s+not\s+(?:a\s+|an\s+|the\s+)?\w+(?:\s+\w+)?\s*[.!?]*\s*$", re.I)),
]
# across two sentences: "It isn't about money. It's about trust." / "Not because I'm angry. Because I'm tired."
HEDGE = re.compile(rf"{NEG_AUX}\s+(?:know|think|mind|care|worry|matter|suppose|believe|doubt|remember|see|understand)\b[^,;:]{{0,12}}[,;:]", re.I)
NEXT_CORRECT = re.compile(rf"^\s*[\"'“‘]?(?:{CORRECT}|but\b|because\b|only\b)", re.I)
COPULA_RE = re.compile(COPULA_NEG, re.I)
NOT_START = re.compile(r"^\s*[\"'“‘]?not\b", re.I)

SENT_SPLIT = re.compile(r"(?<=[.!?…])[\"'”’)\]]*\s+|\n+")
WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")

def sentences(text):
    return [s.strip() for s in SENT_SPLIT.split(text) if s and WORD.search(s)]

def words(text):
    return len(WORD.findall(text))

# a quoted mention of the pattern itself ("its not X, its Y"), with X and Y as stand-ins, is not a use of it
MENTION = re.compile(r"[\"“'‘][^\"”\n]{0,60}?\bX\b[^\"”\n]{0,60}?\bY\b[^\"”\n]{0,40}?[\"”'’]")

def find(text):
    """Every antithesis in the text: a list of {'kind', 'sentence'}. One hit per sentence at most."""
    out, ss = [], sentences(text)
    for i, s in enumerate(ss):
        m = MENTION.sub(' it ', s)
        kind = next((k for k, p in PATTERNS if p.search(m) and not (k == 'not X, it is Y' and HEDGE.search(m))), None)
        if not kind and i + 1 < len(ss) and words(m) <= 25 and NEXT_CORRECT.search(ss[i + 1]) and \
                (COPULA_RE.search(m) or NOT_START.search(m)):
            kind, s = "isn't X. It's Y.", s + ' ' + ss[i + 1]
        if kind: out.append({'kind': kind, 'sentence': s})
    return out

# Tease-then-reveal (v0.5): "What really gave them away was rhythm." / "The real difference is trust." / "The catch? It costs
# money." Short = 3 words or fewer after is/was. Results: evidence/RESULTS_v0.5_reveal.md (it FAILED its pass line on the test
# texts, so it is a note to the writer only and never counts toward a flag, the exit code or the cast-wide note).
REVEAL_RATE = 0.0         # hits per 1,000 words: a note is shown above this (any hit in 150+ words); set on calibration
REVEAL_ADVICE = "This holds back the point and then reveals it. Say the point first."
REV_COP = rf"(?:is|was|are|were|isn{_A}?t|wasn{_A}?t|aren{_A}?t|weren{_A}?t|is\s+not|was\s+not|is\s+never|was\s+never)"
REV_EMPH = (r"(?:real|only|biggest|hardest|easiest|key|true|best|worst|secret|trick|catch|kicker|twist|crucial|"
        r"interesting|funny|strange|weird|surprising|scary|ironic|tricky|actual|bottom|deeper|bigger|telling)")
REV_NOUN = r"(?:difference|answer|truth|reason|secret|trick|catch|kicker|twist|lesson|takeaway|giveaway|tell|clue|culprit|surprise|irony)"
REV_LEAD = r"^[\"'“‘]?(?:and\s+|but\s+|so\s+)?"
REV_WHAT = re.compile(REV_LEAD + rf"what\s+(?!if\b|about\b|an?\s|the\s+hell\b|the\s+heck\b|on\s+earth\b)(?:\w+{_A}?\w*\s+){{1,8}}?{REV_COP}\s+(?P<tail>[^?]+?)[.!…]*[\"'”’]?$", re.I)
REV_THE = re.compile(REV_LEAD + rf"(?:the|my|our|your|his|her|their)\s+(?:(?:{REV_EMPH})\s+(?:\w+\s+){{0,2}}?|(?:\w+\s+){{0,2}}?{REV_NOUN}\s+(?:here\s+|now\s+|though\s+)?)"
                 rf"{REV_COP}\s+(?P<tail>[^?]+?)[.!…]*[\"'”’]?$", re.I)
REV_Q = re.compile(REV_LEAD + rf"(?:the|my|our|your|and\s+the|but\s+the)?\s*(?:\w+\s+){{0,2}}?(?:{REV_NOUN}|result|verdict|outcome|answer)\?[\"'”’]?$", re.I)
def _reveal(s, nxt=None):
    """(kind, tail words) when s holds back its point and reveals it at the end; else None."""
    s = s.strip()
    if s.endswith((':', ',', ';')) or not WORD.search(s): return None
    if s.endswith('?'):
        if REV_Q.match(s) and len(WORD.findall(s)) <= 4 and nxt and not nxt.strip().endswith('?'):
            return 'question', len(WORD.findall(nxt))
        return None
    for name, p in (('what', REV_WHAT), ('the', REV_THE)):
        m = p.match(s)
        if m:
            t = len(WORD.findall(m.group('tail')))
            if t == 0 or t > 12: return None
            return name, t
    return None

def find_reveals(text):
    """Every tease-then-reveal: a list of {'kind', 'sentence', 'short'}. 'question' kinds quote the answer too."""
    out, ss = [], sentences(text)
    for i, s in enumerate(ss):
        c = _reveal(s, ss[i + 1] if i + 1 < len(ss) else None)
        if c:
            out.append({'kind': c[0], 'sentence': s + (' ' + ss[i + 1] if c[0] == 'question' else ''), 'short': c[1] <= 3})
    return out

def spread(lengths):
    """std/mean of a list of lengths; lower = more even."""
    m = statistics.mean(lengths)
    return statistics.pstdev(lengths) / m if m else 0.0

def paragraphs(text):
    return [p for p in re.split(r"\n\s*\n", text) if words(p) >= 5]

def check(text):
    """Counts and flags for one text. Keys: words, hits, rate, antithesis_flag, para_spread, para_flag, sent_spread, sent_flag,
    reveals, reveal_rate, reveal_note (the reveal note never counts as a flag)."""
    n, hits = words(text), find(text)
    r = {'words': n, 'hits': hits, 'rate': round(1000 * len(hits) / n, 2) if n else 0.0}
    r['antithesis_flag'] = n >= MIN_WORDS and r['rate'] > ANTITHESIS_RATE
    ps = [words(p) for p in paragraphs(text)]
    r['para_spread'] = round(spread(ps), 3) if len(ps) >= 3 else None
    r['para_flag'] = bool(PARA_EVEN and r['para_spread'] is not None and r['para_spread'] < PARA_EVEN)
    ss = [words(s) for s in sentences(text)]
    r['sent_spread'] = round(spread(ss), 3) if len(ss) >= 5 else None
    r['sent_flag'] = bool(SENT_EVEN and r['sent_spread'] is not None and r['sent_spread'] < SENT_EVEN)
    rv = find_reveals(text)
    r['reveals'] = rv
    r['reveal_rate'] = round(1000 * len(rv) / n, 2) if n else 0.0
    r['reveal_note'] = n >= MIN_WORDS and r['reveal_rate'] > REVEAL_RATE   # a note only: never part of a flag
    return r

def unlike_own(new_text, own_text):
    """For a line generated live: True when it uses antithesis and the character's own lines rarely do (their rate is at or
    below the human flag line). A character who really talks this way (a preacher, an orator) is left alone."""
    if not find(new_text): return False
    own = check(own_text)
    return own['words'] < MIN_WORDS or own['rate'] <= ANTITHESIS_RATE

def by_character(rows, skip=()):
    """For --ai-habits on a script: rows are (speaker, line, place). Per character: words, rate, flag, up to 3 hits with
    their place. Characters in `skip` are left out."""
    texts, where, rwhere = {}, {}, {}
    for who, line, place in rows:
        if who in skip: continue
        texts.setdefault(who, []).append(line)
        for h in find(line): where.setdefault(who, []).append(dict(h, place=place))
        for h in find_reveals(line): rwhere.setdefault(who, []).append(dict(h, place=place))
    out = {}
    for who, lines in texts.items():
        n = sum(words(l) for l in lines)
        hits = where.get(who, [])
        out[who] = {'words': n, 'hits': len(hits), 'rate': round(1000 * len(hits) / n, 2) if n else 0.0,
                    'checked': n >= MIN_WORDS, 'examples': hits[:3]}
        out[who]['flag'] = out[who]['checked'] and out[who]['rate'] > ANTITHESIS_RATE
        rv = rwhere.get(who, [])
        out[who]['reveals'] = len(rv)
        out[who]['reveal_rate'] = round(1000 * len(rv) / n, 2) if n else 0.0
        out[who]['reveal_examples'] = rv[:3]
        out[who]['reveal_note'] = out[who]['checked'] and out[who]['reveal_rate'] > REVEAL_RATE
    return out

def reveal_cast_note(res):
    """The cast-wide tease-then-reveal note: shown only when at least 2 checked characters, and at least half of them, use it.
    One character who talks this way is left alone (it may be on purpose)."""
    checked = {w: c for w, c in res.items() if c['checked']}
    using = [w for w, c in checked.items() if c.get('reveal_note')]
    if len(using) < 2 or len(using) * 2 < len(checked): return []
    out = [f"**Tease-then-reveal: {len(using)} of {len(checked)} characters do it.** (\"What really gave them away was rhythm.\", "
           f"\"The real difference is trust.\") When most of a cast holds back the point and then reveals it, it is usually the "
           f"writer's habit, not the characters'. {REVEAL_ADVICE} A note only: this check missed its pass line, so it never "
           f"counts toward calling something AI."]
    for w in using:
        out += [f"- {w}, {h['place']}: \"{h['sentence']}\"" for h in res[w]['reveal_examples'][:2]]
    return out + [""]

def report_md(res):
    """The --ai-habits section of the voice report."""
    checked = {w: c for w, c in res.items() if c['checked']}
    flagged = [w for w, c in checked.items() if c['flag']]
    out = ["## AI habits (optional check)",
           f"Antithesis (\"it's not X, it's Y\", \"doesn't X, it just Y\", \"not only X but Y\") is a habit writing AIs lean on. "
           f"People use it too. A character is listed when their lines use it more than {ANTITHESIS_RATE:g} times per "
           f"1,000 words, which 95% of the human texts we measured did not. This is a style note, not an AI detector.", ""]
    if not checked:
        return '\n'.join(out + ["No character has enough lines to check yet.", ""])
    if not flagged:
        out.append(f"No character leans on it ({len(checked)} checked).")
    if len(flagged) >= 2 and len(flagged) * 2 >= len(checked):
        out.append(f"**{len(flagged)} of {len(checked)} characters share this habit.** When most of a cast shares one habit "
                   f"it is usually the writer's (or the writing AI's), not the characters'.")
    out += reveal_cast_note(res)
    for w in flagged:
        c = checked[w]
        out.append(f"### {w}: {c['hits']} in {c['words']:,} words ({c['rate']:g} per 1,000)")
        out += [f"- {h['place']}: \"{h['sentence']}\"" for h in c['examples']]
        out.append("Ask whether this character really argues this way. If not, say the second half plainly, without the "
                   "\"not\" half first.")
    return '\n'.join(out + [""])

def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog='python -m characterguard.habits', description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('file', help="a text file, or '-' to read typed or piped text")
    a = ap.parse_args(argv)
    try: text = sys.stdin.read() if a.file == '-' else open(a.file, encoding='utf-8').read()
    except OSError as e: print(f"CharacterGuard: could not read {a.file}: {e.strerror}.", file=sys.stderr); return 2
    r = check(text)
    print(f"CharacterGuard AI habits: {r['words']:,} words, {len(r['hits'])} antithesis ({r['rate']:g} per 1,000 words; "
          f"flag line {ANTITHESIS_RATE:g}).")
    for h in r['hits']: print(f"  - \"{h['sentence']}\"")
    if r['words'] < MIN_WORDS: print(f"  Under {MIN_WORDS} words: the rate means little; read the lines above instead.")
    elif r['antithesis_flag']: print("  Leans on antithesis more than 95% of the human texts measured. Try saying the second half plainly.")
    if r['para_flag']: print(f"  Paragraphs are unusually even in length (spread {r['para_spread']}, flag line {PARA_EVEN}).")
    if r['sent_flag']: print(f"  Sentences are unusually even in length (spread {r['sent_spread']}, flag line {SENT_EVEN}).")
    for x in r['reveals']:
        print(f"  - Tease-then-reveal: \"{x['sentence']}\" {REVEAL_ADVICE}")
    if r['reveals']: print("    (A note only. People write this way too, and this check missed its pass line, so it never counts as a flag.)")
    print("  A style note, not an AI detector. People use these habits too.")
    return 1 if (r['antithesis_flag'] or r['para_flag'] or r['sent_flag']) else 0

if __name__ == '__main__': sys.exit(main())
