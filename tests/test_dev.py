"""Checks that guard VoiceGuard's developer tool. Each was proven by breaking its feature on purpose (see RESULTS.md).
Run: python -m unittest discover tests"""
import json, os, subprocess, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
from characterguard.readers import read_script, ScriptError
from characterguard import drift
EX = os.path.join(ROOT, 'examples'); FORMATS = ['school_for_scandal.csv', 'school_for_scandal_unreal.json',
      'school_for_scandal.yarn', 'school_for_scandal.ink', 'school_for_scandal.txt']
PLANT = json.load(open(os.path.join(HERE, 'planted.json')))
_cache = {}
def result():
    if 'r' not in _cache: _cache['r'] = drift.analyse(read_script(os.path.join(EX, FORMATS[0])))
    return _cache['r']

class Readers(unittest.TestCase):
    def test_every_format_reads_the_same_lines(self):           # V001
        base = [(s.upper(), t) for s, t, _ in read_script(os.path.join(EX, FORMATS[0]))]
        for f in FORMATS[1:]:
            got = [(s.upper(), t) for s, t, _ in read_script(os.path.join(EX, f))]
            self.assertEqual(len(got), len(base), f); self.assertEqual(got[:50], base[:50], f)
    def test_plain_errors(self):                                  # V002
        with self.assertRaises(ScriptError) as e: read_script('no_such_file.csv')
        self.assertIn('not found', str(e.exception))

class Drift(unittest.TestCase):
    def test_planted_block_is_the_most_off(self):                 # V003: the lines planted under Sir Peter rank as his worst
        m = result()['characters'][PLANT['speaker']]['most_off']
        a, b = [int(x) for x in m['where'].replace('row ', '').split(' to ')]
        self.assertTrue(PLANT['planted_from'] <= a and b <= PLANT['planted_to'], m)   # inside the planted rows
    def test_leave_one_out(self):                                 # V004: a block is never judged against a voice that contains it
        r = result()['characters']
        self.assertGreater(r[PLANT['speaker']]['most_off']['how_far_off'], 0.8)
    def test_gate_fails_on_strong_flags_only(self):               # V005 (v0.2: ordinary flags no longer stop a build)
        p = subprocess.run([sys.executable, '-m', 'characterguard', os.path.join(EX, FORMATS[0]), '--gate', '--out',
                            os.path.join(HERE, '_out.md'), '--accepted', os.path.join(HERE, '_none.txt')], cwd=ROOT,
                           capture_output=True, text=True)
        n = sum(1 for c in result()['characters'].values() for f in c['flagged'] if f['strong'])
        self.assertEqual(p.returncode, 1 if n else 0, p.stdout + p.stderr)
    def test_gate_stops_on_a_strong_flag(self):                   # V006: with a strong flag present, --gate exits 1
        from characterguard.__main__ import main
        keep = drift.STRONG; drift.STRONG = 0.5                     # make the planted block count as strong
        try: code = main([os.path.join(EX, FORMATS[0]), '--gate', '--out', os.path.join(HERE, '_out.md'),
                          '--accepted', os.path.join(HERE, '_none.txt')])
        finally: drift.STRONG = keep
        self.assertEqual(code, 1)

class SmallCast(unittest.TestCase):
    def test_two_characters_can_be_flagged(self):                 # V007: v0.1 could never pass 2.0 with two characters
        rows = read_script(os.path.join(EX, FORMATS[0])); who = PLANT['speaker'].upper()
        w = {}
        for s, t, _ in rows: w[s.upper()] = w.get(s.upper(), 0) + len(t.split())
        other = max((k for k in w if k != who), key=w.get)
        two = [(s, t, f) for s, t, f in rows if s.upper() in (who, other)]
        r = drift.analyse(two)
        self.assertEqual(len(r['characters']), 2)
        m = r['characters'][PLANT['speaker']]['most_off']
        a, b = [int(x) for x in m['where'].replace('row ', '').split(' to ')]
        self.assertTrue(PLANT['planted_from'] <= a and b <= PLANT['planted_to'], m)
        self.assertGreater(m['how_far_off'], drift.THRESHOLD, m)

class Reading(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(HERE, '_reading.txt')
        open(self.path, 'w').write("ALICE: I came at dawn. BOB: You did not.\nThe narrator: enters quietly.\n"
                                   "BOB: I mean [really] this.\nALICE: Yes.\nBOB: No.\nALICE: Fine.\nBOB: Good.\n")
    def tearDown(self): os.remove(self.path)
    def test_doubtful_reading_is_reported(self):                  # V008: nothing is guessed away silently
        from characterguard.readers import reading_notes
        notes = ' '.join(reading_notes(read_script(self.path)))
        self.assertIn("'The narrator'", notes); self.assertIn('second speaker', notes); self.assertIn('[really]', notes)
    def test_long_speech_is_split(self):                          # V009: blocks stay near 250 words
        long = ' '.join(f"This is sentence number {i} of a very long speech." for i in range(60))
        out = drift.split_long([('ALICE', long, 'line 7')])
        self.assertIn(len(out), (2, 3)); self.assertTrue(all('line 7 (part' in w for _, _, w in out))
        self.assertTrue(all(len(t.split()) <= 400 for _, t, _ in out))
    def test_game_script_lines_are_read(self):                    # V010: parentheticals and Ink choice text keep the line
        p = os.path.join(HERE, '_game.ink')
        open(p, 'w').write("ORLA (whispering): Quiet now.\n* [Yes] JOE: Fine, I go first.\n+ [No] (sad) JOE: Then we wait.\n"
                           "NARRATOR: The rain stops.\n")
        try:
            from characterguard.readers import reading_notes
            rows = read_script(p)
            self.assertEqual([(s, t) for s, t, _ in rows][:3], [('ORLA', 'Quiet now.'), ('JOE', 'Fine, I go first.'), ('JOE', 'Then we wait.')])
            self.assertIn('look like narration', ' '.join(reading_notes(rows)))   # a narration label is pointed out
        finally: os.remove(p)

import random
def manual(rnd, k=12):                                            # distinct router-manual sentences, nothing like the play
    V = ['press', 'hold', 'select', 'open', 'check', 'restart', 'unplug', 'connect', 'save', 'update', 'install', 'remove']
    O = ['the reset button', 'the status light', 'the network cable', 'the settings page', 'the power adapter', 'the router',
         'the firmware', 'the default password', 'the device list', 'the admin panel', 'the backup file', 'the security key']
    T = ['for ten seconds', 'before you continue', 'after the update', 'if the light stays amber', 'when prompted',
         'from the main menu', 'on the back panel', 'within five minutes', 'using a browser', 'in the next step']
    return ' '.join(f"{rnd.choice(V).capitalize()} {rnd.choice(O)} {rnd.choice(T)}." for _ in range(k))

class OutOfCast(unittest.TestCase):
    """A block unlike ANY voice in the cast (v0.1 and the first v0.2 build missed these: the gap to the nearest other
    voice stays small when a block is far from everyone)."""
    def rows(self, n, k=12):
        rows = read_script(os.path.join(EX, FORMATS[0]))
        pos = int(len(rows) * 0.8)
        rnd = random.Random(1)
        return rows[:pos] + [('Charles', manual(rnd, k), f'OUT {j}') for j in range(n)] + rows[pos:]
    def test_unlike_anyone_is_flagged(self):                      # V011
        f = drift.analyse(self.rows(3))['characters']['Charles']['flagged']
        self.assertTrue(any('OUT' in x['where'] and x['kind'] == 'unlike their own other lines' for x in f), f)
        self.assertFalse(any('OUT' in x['where'] for x in drift.analyse(self.rows(0))['characters']['Charles']['flagged']))
    def test_drift_that_runs_on_does_not_become_the_voice(self):  # V012: one re-estimate keeps odd blocks out of the voice
        f = drift.analyse(self.rows(9))['characters']['Charles']['flagged']
        self.assertGreaterEqual(sum('OUT' in x['where'] for x in f), 2, [x['where'] for x in f])
    def test_sample_lines_are_not_the_drift(self):                # V013: 'how they really sound' never quotes the odd lines
        f = drift.analyse(self.rows(27, 4))['characters']['Charles']['flagged']   # 27 short speeches, each quotable
        self.assertTrue(f)
        for x in f: self.assertFalse(any(w in t for t in x['their_own_lines'] for w in ('router', 'firmware', 'button', 'cable')), x['their_own_lines'])

class V021(unittest.TestCase):
    """v0.2.1: fixes from the third and fourth outside reviews (PASSLINES.md, amendment 1)."""
    def tmp(self, name, text):
        p = os.path.join(HERE, name); open(p, 'w', encoding='utf-8').write(text); self.addCleanup(os.remove, p); return p
    def test_every_unread_line_is_listed(self):                    # V014 (R1)
        from characterguard.readers import reading_notes
        p = self.tmp('_r.yarn', "title: S\n---\nThe rain falls.\nÉlise: We leave.\n-> Sure.\n-> Joe: No chance.\n"
                                "JOE: I'm #1 here. #line:a1\nCUT TO:\n===\n")
        rows = read_script(p); notes = ' '.join(reading_notes(rows))
        self.assertEqual([(s, t) for s, t, _ in rows], [('Élise', 'We leave.'), ('Joe', 'No chance.'), ('JOE', "I'm #1 here.")])
        for bit in ('The rain falls.', 'Sure.', 'CUT TO:'): self.assertIn(bit, notes)
    def test_screenplay_brackets_and_transitions(self):           # V015 (R1)
        from characterguard.readers import reading_notes
        p = self.tmp('_r.txt', "JOE\n(whispering)\nHello there.\n(beat) Then we wait.\nCUT TO:\nThe door opens.\n")
        rows = read_script(p); notes = ' '.join(reading_notes(rows))
        self.assertEqual([t for _, t, _ in rows], ['Hello there.', 'Then we wait.'])
        self.assertIn('(whispering)', notes); self.assertIn('The door opens.', notes)
    def test_ink_divert_is_not_spoken(self):                      # V016 (R1)
        p = self.tmp('_r.ink', "JOE: Go now. -> END\n-> knot_two\nJOE: Fine.\n")
        self.assertEqual([t for _, t, _ in read_script(p)], ['Go now.', 'Fine.'])
    def test_row_key_is_never_the_speaker(self):                  # V017 (R2)
        rows = [{'Name': f'Row_{i}', 'CharacterID': 'ORLA' if i % 2 else 'JOE', 'Text': f'Line {i}.'} for i in range(10)]
        p = self.tmp('_r.json', json.dumps(rows))
        self.assertEqual({s for s, _, _ in read_script(p)}, {'ORLA', 'JOE'})
        keyed = self.tmp('_k.json', json.dumps([{'Name': f'Row_{i}', 'Text': f'Line {i}.'} for i in range(10)]))
        with self.assertRaises(ScriptError): read_script(keyed)       # a row key is never read as the speaker
    def test_blank_speaker_rows_are_listed(self):                 # V018 (R1)
        from characterguard.readers import reading_notes
        p = self.tmp('_r.csv', "Speaker,Text\nJOE,Hi.\n,The wind howls.\nJOE,Bye.\n")
        self.assertIn('The wind howls.', ' '.join(reading_notes(read_script(p))))
    def test_reads_do_not_share_notes(self):                       # V019 (R3)
        a = read_script(self.tmp('_a.txt', "JOE: I [really] mean it.\nJOE: Yes.\n"))
        read_script(self.tmp('_b.txt', "MARA: Fine.\nMARA: Good.\n"))
        self.assertTrue(a.removed)
    def test_gate_exits_2_when_unreadable(self):                  # V020 (R4a)
        from characterguard.__main__ import main
        p = self.tmp('_small.txt', "JOE: Hello there.\nMARA: Fine.\n")
        self.assertEqual(main([p, '--gate', '--out', os.path.join(HERE, '_out.md')]), 2)
    def test_accepted_flags_do_not_stop_the_gate(self):           # V021 (R4b)
        from characterguard.__main__ import main
        acc = os.path.join(HERE, '_acc.txt'); self.addCleanup(lambda: os.path.exists(acc) and os.remove(acc))
        args = [os.path.join(EX, FORMATS[0]), '--out', os.path.join(HERE, '_out.md'), '--accepted', acc]
        keep = drift.STRONG; drift.STRONG = 0.5
        try:
            self.assertEqual(main(args + ['--gate']), 1)
            main(args + ['--accept-current'])
            self.assertEqual(main(args + ['--gate']), 0)
        finally: drift.STRONG = keep
    def test_dash_and_ellipsis_typing_does_not_matter(self):      # V022 (R5)
        from characterguard.core import tokens
        self.assertEqual(tokens("Wait -- no – no — yes - fine... so… ok"), tokens("Wait — no — no — yes — fine. so. ok"))
    def test_reasons_skip_pronouns_and_show_counts(self):         # V023 (R7)
        for c in result()['characters'].values():
            for f in c['flagged']:
                self.assertTrue(all('expected' in x for x in f['why']))
                self.assertFalse(any(f"'{w}'" in x for x in f['why'] for w in ('i', 'he', 'sir', 'you')), f['why'])
        from characterguard.__main__ import main
        main([os.path.join(EX, FORMATS[0]), '--out', os.path.join(HERE, '_out.md')])
        self.assertIn("Don't edit to these numbers", open(os.path.join(HERE, '_out.md'), encoding='utf-8').read())
    def test_json_copy_does_not_overwrite_report(self):           # V024 (R8)
        from characterguard.__main__ import main
        out = os.path.join(HERE, '_rep.json'); self.addCleanup(lambda: [os.remove(x) for x in (out, os.path.join(HERE, '_rep.voice.json')) if os.path.exists(x)])
        main([os.path.join(EX, FORMATS[0]), '--out', out])
        self.assertTrue(open(out, encoding='utf-8').read().startswith('# CharacterGuard'))

if __name__ == '__main__': unittest.main()
