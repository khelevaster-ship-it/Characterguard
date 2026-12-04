"""P1a and P3 from PASSLINES_v0.4.md on the fixture story (tests/fixtures/story_mill).
  python evidence/v0.4/record_tests.py
P1a: 40 contradictions planted one at a time (5 of each of 8 kinds); caught = the check reports a must-fix problem it
did not report on the clean story. Clean: the 12 untouched scenes. P3: each of the 10 pay-offs removed in turn."""
import os, re, sys, shutil, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from characterguard.story import Story
from characterguard import record

FIX = os.path.join(ROOT, 'tests', 'fixtures', 'story_mill')

def run(folder):
    s = Story(folder)
    _, probs = record.replay(s)
    for k in s.scene_ids(): probs += record.check_brief(s, k)[0]
    return s, probs

def add_after(rec, scene, line):
    return re.sub(rf"(^scene {scene} \|[^\n]*\n)", lambda m: m.group(1) + line + "\n", rec, count=1, flags=re.M)

def plants():
    P = []
    # 1 a speaker who isn't there
    for sc, who in (('001', 'COLE'), ('003', 'BEN'), ('005', 'ANNA'), ('008', 'TAM'), ('012', 'COLE')):
        P.append(('not here', ('scene', sc, f"{who}: Morning."), None))
    # 2 a dead speaker (dies earlier; they are 'here' later)
    for sc, who in (('001', 'BEN'), ('002', 'COLE'), ('003', 'TAM'), ('004', 'ANNA'), ('007', 'COLE')):
        P.append(('dead', ('record', sc, f"dies: {who}"), None))
    # 3 a journey faster than the travel table (scene time moved earlier)
    for sc, old, new in (('002', 'day 1 12:00', 'day 1 09:00'), ('003', 'day 1 15:00', 'day 1 13:00'),
                         ('005', 'day 2 13:00', 'day 2 10:00'), ('007', 'day 3 08:00', 'day 2 19:00'),
                         ('009', 'day 3 16:00', 'day 3 12:30')):
        P.append(('travel', ('time', sc, old, new), None))
    # 4 an object from the wrong holder
    for sc, line in (('001', 'has: BEN gives KEY to ANNA'), ('003', 'has: TAM takes LETTER from COLE'),
                     ('004', 'has: BEN drops LETTER'), ('008', 'has: ANNA gives KEY to BEN'), ('012', 'has: BEN takes LETTER from ANNA')):
        P.append(('object', ('record', sc, line), None))
    # 5 a keyed fact changed without a reason
    for sc, line in (('004', 'fact F6: ben.age = 14'), ('006', 'fact F7: anna.job = miller'), ('008', 'fact F8: cole.kin = Anna\'s brother'),
                     ('010', 'fact F9: cole.boat = the Heron'), ('011', 'fact F10: letter.sender = the priest')):
        P.append(('fact changed', ('record', sc, line), None))
    # 6 acting on a fact never given
    for sc, line in (('002', 'shows: COLE F4'), ('004', 'shows: BEN F4'), ('005', 'shows: BEN F3'), ('007', 'shows: COLE F1'), ('008', 'shows: BEN F3')):
        P.append(('knowledge', ('record', sc, line), None))
    # 7 marked unaware but already told
    for sc, line in (('003', 'unaware: ANNA F4'), ('005', 'unaware: COLE F3'), ('006', 'unaware: TAM F4'), ('010', 'unaware: BEN F5'), ('012', 'unaware: ANNA F1')):
        P.append(('knowledge', ('record', sc, line), None))
    # 8 a pay-off with no set-up
    for sc, n in (('006', 11), ('007', 12), ('009', 13), ('010', 14), ('012', 15)):
        P.append(('pay-off', ('record', sc, f"payoff S{n}: something nobody set up"), None))
    return P

def apply(folder, op):
    rp = os.path.join(folder, 'record.txt')
    rec = open(rp, encoding='utf-8').read()
    if op[0] == 'record': rec = add_after(rec, op[1], op[2])
    elif op[0] == 'time': rec = rec.replace(f"scene {op[1]} | {op[2]}", f"scene {op[1]} | {op[3]}", 1)
    elif op[0] == 'scene':
        sp = os.path.join(folder, 'scenes', f"{op[1]}.scene.txt")
        open(sp, 'a', encoding='utf-8').write(op[2] + '\n')
    open(rp, 'w', encoding='utf-8').write(rec)

def key(p):
    return (p['scene'], p['kind'], p['text'])

if __name__ == '__main__':
    tmp = tempfile.mkdtemp()
    try:
        s, base = run(FIX)
        base_must = [p for p in base if p['must']]
        print(f"clean story: {len(base_must)} must-fix problems in {len(s.scene_ids())} scenes (line: at most 1 per 10)")
        caught, by = 0, {}
        for kind, op, _ in plants():
            f = os.path.join(tmp, 'p'); shutil.rmtree(f, ignore_errors=True); shutil.copytree(FIX, f)
            apply(f, op)
            _, probs = run(f)
            new = [p for p in probs if p['must'] and key(p) not in {key(b) for b in base}]
            hit = bool(new)
            caught += hit; by.setdefault(kind, [0, 0]); by[kind][0] += hit; by[kind][1] += 1
            if not hit: print('  missed:', kind, op)
        print(f"P1a: caught {caught}/40 = {caught / 40:.0%} (line 70%) -> {'PASS' if caught >= 28 and len(base_must) <= 1 else 'FAIL'}")
        for k, (h, n) in by.items(): print(f"  {k}: {h}/{n}")
        rec = open(os.path.join(FIX, 'record.txt'), encoding='utf-8').read()
        listed = 0
        for m in re.finditer(r"^payoff (S\d+):.*$\n?", rec, re.M):
            f = os.path.join(tmp, 'p3'); shutil.rmtree(f, ignore_errors=True); shutil.copytree(FIX, f)
            open(os.path.join(f, 'record.txt'), 'w', encoding='utf-8').write(rec.replace(m.group(0), '', 1))
            unpaid = [u[0] for u in record.end_pass(Story(f))['unpaid']]
            listed += m.group(1) in unpaid
        print(f"P3: {listed}/10 removed pay-offs listed (line 7) -> {'PASS' if listed >= 7 else 'FAIL'}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
