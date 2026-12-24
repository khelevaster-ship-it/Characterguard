"""Prove each tease-then-reveal test by breaking its feature on purpose (as evidence/v0.4/prove_breaks.py).
python evidence/v0.5/prove_breaks.py"""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = 'characterguard/habits.py'
BREAKS = [  # (proof id, test, old text, new text); a list of texts breaks several places at once
    ('R01', 'Reveal.test_catches_each_example', "        c = _reveal(s, ss[i + 1] if i + 1 < len(ss) else None)", "        c = None"),
    ('R02', 'Reveal.test_catches_each_example', "'short': c[1] <= 3})", "'short': c[1] <= 0})"),
    ('R03', 'Reveal.test_leaves_questions_and_plain_lines_alone', ["    if s.endswith('?'):\n", '{REV_COP}\\s+(?P<tail>[^?]+?)[.!…]*[\\"\'”’]?$", re.I)\nREV_THE'], ["    if s.endswith('?') and False:\n", '{REV_COP}\\s+(?P<tail>.+?)[.!…]*[\\"\'”’]?$", re.I)\nREV_THE']),  # both question guards off
    ('R04', 'Reveal.test_leaves_questions_and_plain_lines_alone', "(?!if\\b|about\\b|an?\\s|", "(?!if\\b|about\\b|"),
    ('R05', 'Reveal.test_human_shape_is_long_and_never_a_flag', "    r['reveal_note'] = n >= MIN_WORDS and r['reveal_rate'] > REVEAL_RATE",
     "    r['reveal_note'] = n >= MIN_WORDS and r['reveal_rate'] > REVEAL_RATE\n    r['antithesis_flag'] = r['antithesis_flag'] or r['reveal_note']"),
    ('R06', 'Reveal.test_quotes_and_advises_without_rewriting', "        print(f\"  - Tease-then-reveal: \\\"{x['sentence']}\\\" {REVEAL_ADVICE}\")", "        pass"),
    ('R07', 'Reveal.test_one_character_alone_but_the_whole_cast_noted', "    if len(using) < 2 or len(using) * 2 < len(checked): return []", "    if not using: return []"),
    ('R08', 'Reveal.test_one_character_alone_but_the_whole_cast_noted', "    using = [w for w, c in checked.items() if c.get('reveal_note')]", "    using = []"),
]
def run(test):
    return subprocess.run([sys.executable, '-m', 'unittest', f'tests.test_habits.{test}'], cwd=ROOT, capture_output=True).returncode == 0
if __name__ == '__main__':
    bad = 0; p = os.path.join(ROOT, H)
    for pid, test, old, new in BREAKS:
        orig = open(p, encoding='utf-8').read()
        olds, news = (old, new) if isinstance(old, list) else ([old], [new])
        if any(orig.count(o) != 1 for o in olds): print(f"{pid}: break text not found once"); bad += 1; continue
        broken = orig
        for o, n in zip(olds, news): broken = broken.replace(o, n)
        open(p, 'w', encoding='utf-8').write(broken)
        try: passed = run(test)
        finally: open(p, 'w', encoding='utf-8').write(orig)
        print(f"{pid} {test}: {'STILL PASSES (not proven)' if passed else 'fails as it should'}"); bad += passed
    print('all proven' if not bad else f'{bad} not proven'); sys.exit(1 if bad else 0)
