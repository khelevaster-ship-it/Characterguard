"""C1, C1b, V1 and S1 from PASSLINES_v0.4.md: set the lines on calibration plays, then test once on the test plays.
  python evidence/v0.4/voice_tests.py DATA_FOLDER
Prints the lines to copy into characterguard/casting.py and the results. Proof script only."""
import os, sys, statistics
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plays
from characterguard import casting as C

def take(lines, n, start=0):
    """Whole speeches from index `start` until about n words; returns (text, next index)."""
    out, w, i = [], 0, start
    while i < len(lines) and w < n:
        out.append(lines[i]); w += len(lines[i].split()); i += 1
    return ' '.join(out), i

def blocks(lines, start, size=200):
    out, i = [], start
    while i < len(lines):
        t, i = take(lines, size, i)
        if len(t.split()) >= size * 0.8: out.append(t)
    return out

def pct(xs, q):
    xs = sorted(xs); k = (len(xs) - 1) * q / 100
    lo = int(k); hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)

def casting_samples(cast):
    """Per character: (420-word sample from the first half, 420 from the second half, 1,250-word bank)."""
    out = {}
    for w, ls in cast.items():
        h = len(ls) // 2
        a, _ = take(ls, 420); b, _ = take(ls, 420, h); bank, _ = take(ls, 1250)
        if len(a.split()) >= 380 and len(b.split()) >= 380: out[w] = (a, b, bank)
    return out

def c1(split, folder, raw=True):
    good = total = 0; diff_d, same_d = [], []
    for title, rows in plays.load(folder, split).items():
        s = casting_samples(plays.by_character(rows, 1500))
        vs = {w: [C.vec(x) for x in t] for w, t in s.items()}
        for A in vs:
            for B in vs:
                if A == B: continue
                total += 1
                if raw: good += C.dist(vs[A][0], vs[A][1]) < C.dist(vs[A][0], vs[B][0])
                else:
                    sc = C.scaled(vs[A][1], {w: vs[w][0] for w in vs}); good += sc[A] < sc[B]
                diff_d.append(C.dist(vs[A][1], vs[B][2]))       # audition-size sample vs another's bank
            same_d.append(C.dist(vs[A][1], vs[A][2]))
    return good, total, diff_d, same_d

def v1(split, folder, raw=False):
    ins, planted = [], []
    for title, rows in plays.load(folder, split).items():
        cast = plays.by_character(rows, 1700)
        banks, rest = {}, {}
        for w, ls in cast.items():
            t, i = take(ls, 1250); banks[w] = C.vec(t); rest[w] = blocks(ls, i)
        for w in cast:
            others = {o: b for o, b in banks.items() if o != w}
            if not others: continue
            for blk in rest[w]: ins.append(C.voice_score(blk, banks[w], others, raw)[0])
            for o in others:
                for blk in rest[o][:3]: planted.append(C.voice_score(blk, banks[w], others, raw)[0])
    return ins, planted

def s1(split, folder):
    diff, untouched, flat = [], [], []
    for title, rows in plays.load(folder, split).items():
        cast = plays.by_character(rows, 2500)
        rec, extra = {}, {}
        for w, ls in cast.items():
            _, i = take(ls, 1250); r, j = take(ls, 600, i); rec[w] = r
            extra[w] = ls[j:]
        names = sorted(cast)
        for a in names:
            for b in names:
                if a >= b: continue
                d = C.dist(rec[a], rec[b]); diff.append(d); untouched.append(d)
                al, _ = take(extra[a], 300)                       # A's lines from after A's recent sample
                bh, _ = take(cast[b][len(cast[b]) // 2:], 300)    # and B's own lines: half and half
                mixed = al + ' ' + bh
                flat.append(C.dist(rec[a], mixed))
    return diff, untouched, flat

def attempt2(folder):
    g, t, _, _ = c1('cal', folder, raw=False)
    print(f"attempt 2 calibration C1: {g}/{t}")
    ins, pl = v1('cal', folder, raw=False)
    flag = pct(ins, 92.5)
    print(f"attempt 2 calibration V1: VOICE_FLAG={flag:.4f}; cal FA {sum(x > flag for x in ins)/len(ins):.1%} catch {sum(x > flag for x in pl)/len(pl):.1%}")
    print("---- attempt 2, test plays ----")
    g, t, _, _ = c1('test', folder, raw=False)
    print(f"C1: {g}/{t} = {g/t:.1%} (line 75%) -> {'PASS' if g/t >= .75 else 'FAIL'}")
    ins, pl = v1('test', folder, raw=False)
    fa, catch = sum(x > flag for x in ins) / len(ins), sum(x > flag for x in pl) / len(pl)
    print(f"V1: false alarms {fa:.1%} ({sum(x > flag for x in ins)}/{len(ins)}), caught {catch:.1%} ({sum(x > flag for x in pl)}/{len(pl)}) -> {'PASS' if fa <= .10 and catch >= .5 else 'FAIL'}")

if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[2] == 'attempt2':
    attempt2(sys.argv[1]); sys.exit()

if __name__ == '__main__':
    folder = sys.argv[1]
    g, t, diff_d, same_d = c1('cal', folder)
    TOO_CLOSE, TOO_FAR = pct(diff_d, 10), pct(diff_d, 99)
    print(f"calibration C1: {g}/{t}; TOO_CLOSE={TOO_CLOSE:.4f} TOO_FAR={TOO_FAR:.4f} (same-char median {statistics.median(same_d):.3f}, diff median {statistics.median(diff_d):.3f})")
    ins, pl = v1('cal', folder, raw=True)
    VOICE_FLAG = pct(ins, 92.5)
    print(f"calibration V1: in-voice {len(ins)}, planted {len(pl)}; VOICE_FLAG={VOICE_FLAG:.4f}; cal FA {sum(x > VOICE_FLAG for x in ins)/len(ins):.1%} catch {sum(x > VOICE_FLAG for x in pl)/len(pl):.1%}")
    diff, _, flat_cal = s1('cal', folder)
    ALIKE = pct(diff, 10)
    print(f"calibration S1: pairs {len(diff)}; ALIKE={ALIKE:.4f}; cal flattened flagged {sum(x < ALIKE for x in flat_cal)}/{len(flat_cal)}")
    print("---- test plays ----")
    g, t, diff_t, same_t = c1('test', folder)
    print(f"C1: {g}/{t} = {g/t:.1%} (line 75%) -> {'PASS' if g/t >= .75 else 'FAIL'}")
    print(f"C1b: different-character pairs called too close {sum(x < TOO_CLOSE for x in diff_t)/len(diff_t):.1%}; same-character pairs called too far {sum(x > TOO_FAR for x in same_t)/len(same_t):.1%}; same-character called too close {sum(x < TOO_CLOSE for x in same_t)/len(same_t):.1%}")
    ins, pl = v1('test', folder, raw=True)
    fa, catch = sum(x > VOICE_FLAG for x in ins) / len(ins), sum(x > VOICE_FLAG for x in pl) / len(pl)
    print(f"V1: false alarms {fa:.1%} ({sum(x > VOICE_FLAG for x in ins)}/{len(ins)}), caught {catch:.1%} ({sum(x > VOICE_FLAG for x in pl)}/{len(pl)}) -> {'PASS' if fa <= .10 and catch >= .5 else 'FAIL'}")
    _, unt, flat = s1('test', folder)
    fu, ff = sum(x < ALIKE for x in unt) / len(unt), sum(x < ALIKE for x in flat) / len(flat)
    print(f"S1: untouched flagged {fu:.1%} ({sum(x < ALIKE for x in unt)}/{len(unt)}), flattened flagged {ff:.1%} ({sum(x < ALIKE for x in flat)}/{len(flat)}) -> {'PASS' if fu <= .10 and ff >= .5 else 'FAIL'}")
