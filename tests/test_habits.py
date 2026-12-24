"""Checks that guard the optional AI habits check (v0.3). Each was proven by breaking its feature on purpose; the
failures are recorded in evidence/RESULTS_v0.3.md. Run: python -m unittest discover tests"""
import io, json, os, sys, unittest
from contextlib import redirect_stdout
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
from characterguard import habits
from characterguard.readers import read_script
EX = os.path.join(ROOT, 'examples', 'school_for_scandal.csv')

AI_LIKE = ["The hard part wasnt the AI stuff, its that nobody tells you where to start.",   # typed without apostrophes
           "It doesn't replace your writers, it just catches drift.",
           "It isn't about the money. It's about trust.",
           "This is not only fast but also cheap.",
           "It's a feature, not a bug.",
           "Less talk, more action.",
           "Not because I am angry. Because I am tired.",
           "It is not the money but the principle that matters.",
           "It isn\u2019t about gold \u2014 it\u2019s about the ones we lost."]                  # curly apostrophe, dash
PLAIN = ["I can't come, but I'll call you later.", "It's not perfect, but it works.", "I don't know, it's late.",
         "No, not now.", "Yes, not yet.", "I won't go, I tell you!", "I don't think so, sir.", "We cross at dawn.",
         "Bring the goats in before the rain."]

def ai_speech(k):   # a character who leans on the habit
    return ' '.join(f"It isn't the river {i}. It's the bridge {i}. We don't fear the dark, we just fear the quiet." for i in range(k))
def plain_speech(k):
    return ' '.join(f"Bring the goats {i} in before the rain, and mend the fence by the old oak tree." for i in range(k))

class Finds(unittest.TestCase):
    def test_finds_each_form(self):                                # V025
        for s in AI_LIKE: self.assertTrue(habits.find(s), s)
    def test_leaves_plain_lines_alone(self):                       # V026: concessions, hedges, short replies
        for s in PLAIN: self.assertFalse(habits.find(s), s)
    def test_evenness(self):                                       # V027: even paragraphs and sentences flag, uneven do not
        even = '\n\n'.join(' '.join(['We walk to the river and back again today.'] * 3) for _ in range(5))
        r = habits.check(even); self.assertTrue(r['para_flag'] and r['sent_flag'], r)
        uneven = '\n\n'.join(['Go.', ' '.join(['The rain came down over the hills all night.'] * 6), 'Then nothing at all happened.',
                              'We waited. ' + ' '.join(['The wind kept on and on through every street.'] * 3)])
        r = habits.check(uneven); self.assertFalse(r['para_flag'] or r['sent_flag'], r)
    def test_own_lines_decide_for_live_lines(self):                # V028: an orator who talks this way is left alone
        new = "It isn't the storm. It's the silence after."
        self.assertTrue(habits.unlike_own(new, plain_speech(20)))
        self.assertFalse(habits.unlike_own(new, ai_speech(20)))
        self.assertFalse(habits.unlike_own("Bring the goats in.", plain_speech(20)))

class Script(unittest.TestCase):
    def run_cg(self, *extra):
        from characterguard.__main__ import main
        out = os.path.join(HERE, '_habits.md')
        self.addCleanup(lambda: [os.remove(x) for x in (out, os.path.join(HERE, '_habits.voice.json')) if os.path.exists(x)])
        code = main([EX, '--out', out, '--accepted', os.path.join(HERE, '_none.txt')] + list(extra))
        return code, open(out, encoding='utf-8').read(), json.load(open(os.path.join(HERE, '_habits.voice.json')))
    def test_switch_off_by_default(self):                          # V029: without --ai-habits nothing changes
        _, md, js = self.run_cg()
        self.assertNotIn('AI habits', md); self.assertNotIn('ai_habits', js)
        _, md2, js2 = self.run_cg('--ai-habits')
        self.assertIn('## AI habits', md2); self.assertIn('ai_habits', js2)
        self.assertEqual(md2.split('\n\n## AI habits')[0], md)   # the voice report itself is untouched
    def test_never_changes_the_gate(self):                         # V030: a style note never stops a build
        from characterguard import drift
        keep = drift.STRONG, drift.SELF_STRONG; drift.STRONG = drift.SELF_STRONG = 99   # no strong voice flags: the gate passes
        try: codes = self.run_cg('--gate')[0], self.run_cg('--gate', '--ai-habits')[0]
        finally: drift.STRONG, drift.SELF_STRONG = keep
        self.assertEqual(codes, (0, 0))
    def test_play_by_people_is_not_flagged(self):                  # V031 (H4): Sheridan, 1777
        res = habits.by_character(read_script(EX))
        self.assertLessEqual(sum(c['flag'] for c in res.values()), 1, res)
    def test_character_who_leans_on_it_is_listed(self):            # V032: with places, and the cast-wide note
        rows = [('ORLA', ai_speech(1), f'line {i}') for i in range(12)] + [('JOE', plain_speech(1), f'line {i}') for i in range(12)]
        res = habits.by_character(rows)
        self.assertTrue(res['ORLA']['flag']); self.assertFalse(res['JOE']['flag'])
        md = habits.report_md(res); self.assertIn('### ORLA', md); self.assertIn('line 0', md); self.assertNotIn('share this habit', md)
        rows += [('MAE', ai_speech(1), f'line {i}') for i in range(12)]
        self.assertIn('2 of 3 characters share this habit', habits.report_md(habits.by_character(rows)))

class Alone(unittest.TestCase):
    def test_one_text_on_its_own(self):                            # V033: python -m characterguard.habits FILE
        p = os.path.join(HERE, '_post.txt'); self.addCleanup(lambda: os.path.exists(p) and os.remove(p))
        uneven = ' '.join(f"Go {i}. Bring the goats in before the rain, then mend the fence by the old oak and wait for me there." for i in range(12))
        for text, want in ((ai_speech(12), 1), (uneven, 0)):
            open(p, 'w', encoding='utf-8').write(text)
            with redirect_stdout(io.StringIO()) as f: code = habits.main([p])
            self.assertEqual(code, want, f.getvalue())
        with redirect_stdout(io.StringIO()): self.assertEqual(habits.main(['no_such_file.txt']), 2)

class Mention(unittest.TestCase):
    def test_quoted_pattern_is_not_a_use(self):                   # V043: writing ABOUT "its not X, its Y" is not using it
        for t in ('the "its not X, its Y" thing everyone jokes about? is real.',
                  "People mock the “it’s not X, it’s Y” line.", "the 'not X but Y' habit"):
            self.assertEqual(habits.find(t), [], t)
        said = '"It isn\'t the money," she said. "It\'s the trust."'   # quoted dialogue still counts
        self.assertEqual(len(habits.find(said)), 1)

if __name__ == '__main__': unittest.main()


class Reveal(unittest.TestCase):
    """Tease-then-reveal (v0.5). It missed its pass line (evidence/RESULTS_v0.5_reveal.md), so it is a note only."""
    CATCH = ["What really gave them away was rhythm.", "The real difference is trust.",
             "The hardest part wasn't the code.", "The catch? It costs money."]
    LEAVE = ["What is the url", "What are we doing with this?", "tell me what you think is best", "Rhythm gave it away."]
    def test_catches_each_example(self):                           # V077: the owner's four examples, short reveals
        for s in self.CATCH:
            hits = habits.find_reveals(s)
            self.assertEqual(len(hits), 1, s); self.assertTrue(hits[0]['short'], s)
        self.assertEqual(habits.find_reveals("The catch? It costs money.")[0]['sentence'], "The catch? It costs money.")
    def test_leaves_questions_and_plain_lines_alone(self):          # V078: real questions, mid-sentence "what", plain version
        for s in self.LEAVE + ["What a difference there is between you!", "What time is it?"]:
            self.assertEqual(habits.find_reveals(s), [], s)
    def test_human_shape_is_long_and_never_a_flag(self):            # V079: one hit alone never means AI
        s = "What we give up is tunnels and water flowing through them."
        hits = habits.find_reveals(s)
        self.assertEqual(len(hits), 1); self.assertFalse(hits[0]['short'])
        body = plain_speech(12)
        r, plain = habits.check(s + ' ' + body), habits.check("We give up tunnels and water flowing through them. " + body)
        self.assertTrue(r['reveal_note']); self.assertFalse(plain['reveal_note'])
        for k in ('antithesis_flag', 'para_flag', 'sent_flag'): self.assertEqual(r[k], plain[k], k)
    def test_quotes_and_advises_without_rewriting(self):            # V080: exact sentence, plain advice, exit code unchanged
        from characterguard.habits import main
        p = os.path.join(HERE, '_reveal.txt')
        open(p, 'w', encoding='utf-8').write("The real difference is trust. Bring the goats in.")
        self.addCleanup(os.remove, p)
        buf = io.StringIO()
        with redirect_stdout(buf): code = main([p])
        out = buf.getvalue()
        self.assertIn('"The real difference is trust."', out)
        self.assertIn("This holds back the point and then reveals it. Say the point first.", out)
        self.assertEqual(code, 0)
    def test_one_character_alone_but_the_whole_cast_noted(self):    # V081: per character; the cast-wide note
        tease = ' '.join(f"What really mattered was the {w}. The real problem is the {w}." for w in
                         ['rain', 'goats', 'fence', 'path', 'roof', 'well'])
        one = [('Preacher', tease + ' ' + plain_speech(10), 'row 1'), ('Ann', plain_speech(12), 'row 2'),
               ('Bo', plain_speech(12), 'row 3'), ('Cy', plain_speech(12), 'row 4')]
        self.assertEqual(habits.reveal_cast_note(habits.by_character(one)), [])
        allc = [(w, tease + ' ' + plain_speech(10), f'row {i}') for i, w in enumerate(['Ann', 'Bo', 'Cy', 'Di'])]
        note = '\n'.join(habits.reveal_cast_note(habits.by_character(allc)))
        self.assertIn('4 of 4 characters do it', note); self.assertIn('Say the point first', note)
        self.assertIn('never counts toward calling something AI', note)
    def test_play_by_people_has_no_cast_note(self):                 # V082 (R3): Sheridan, 1777
        res = habits.by_character(read_script(EX, None, None))
        self.assertEqual(habits.reveal_cast_note(res), [])
        self.assertLessEqual(sum(c['reveal_note'] for c in res.values()), 1)
