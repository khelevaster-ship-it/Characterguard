"""Checks that guard the kit's code checks (v0.4 steps 3 to 12). Each was proven by breaking its feature on purpose; the
failures are recorded in evidence/RESULTS_v0.4.md. They run on the fixture story tests/fixtures/story_mill.
Run: python -m unittest discover tests"""
import csv, io, json, os, re, shutil, sys, tempfile, unittest
from contextlib import redirect_stdout, redirect_stderr
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
from characterguard import kit, record, cards, casting, phrases, storykit, readers
from characterguard.story import Story, read_scene_text

FIX = os.path.join(HERE, 'fixtures', 'story_mill')

class Copy(unittest.TestCase):
    """A fresh copy of the fixture story for each test."""
    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.tmp)
        self.f = os.path.join(self.tmp, 's'); shutil.copytree(FIX, self.f)
    def rec_add(self, scene, line):
        p = os.path.join(self.f, 'record.txt'); t = open(p, encoding='utf-8').read()
        t = re.sub(rf"(^scene {scene} \|[^\n]*\n)", lambda m: m.group(1) + line + "\n", t, count=1, flags=re.M)
        open(p, 'w', encoding='utf-8').write(t)
    def scene_add(self, scene, line):
        with open(os.path.join(self.f, 'scenes', f'{scene}.scene.txt'), 'a', encoding='utf-8') as fh: fh.write(line + '\n')
    def write(self, rel, text):
        with open(os.path.join(self.f, rel), 'w', encoding='utf-8') as fh: fh.write(text)
    def must(self):
        s = Story(self.f); _, p = record.replay(s)
        for k in s.scene_ids(): p += record.check_brief(s, k)[0]
        return [x for x in p if x['must']]

class SceneReading(unittest.TestCase):
    def test_narration_and_directions_kept_apart(self):            # V044
        rows = read_scene_text("// a note\nANNA: (to Ben) Give it here.\nNARRATION: Rain on the roof.\nBen: No.\n")
        self.assertEqual(rows, [('ANNA', 'Give it here.', 2), ('NARRATION', 'Rain on the roof.', 3), ('BEN', 'No.', 4)])

class CardRules(Copy):
    def test_never_word_is_must_fix(self):                         # V045
        self.scene_add('004', 'BEN: Indeed, the dog is gone.')
        hits = cards.never_words(Story(self.f), '004')
        self.assertEqual([(h['who'], h['word']) for h in hits], [('BEN', 'indeed')])
        with redirect_stdout(io.StringIO()): self.assertEqual(kit.main(['check', self.f, '004']), 1)
        with redirect_stdout(io.StringIO()): self.assertEqual(kit.main(['check', FIX, '004']), 0)
    def test_copied_lines(self):                                   # V046: approved lines and earlier scenes
        self.scene_add('007', 'ANNA: Up. The cart won\'t wait for you.')
        self.scene_add('008', "BEN: I'm counting gulls. A penny for every ten.")
        s = Story(self.f)
        self.assertTrue(any("approved" in h['from'] for h in cards.copied_lines(s, '007')))
        self.assertTrue(any(h['from'] == 'scene 005' for h in cards.copied_lines(s, '008')))
        self.assertEqual(cards.copied_lines(Story(FIX), '007'), [])
    def test_missing_point_is_pointed_at(self):                    # V047
        p = os.path.join(self.f, 'scenes', '008.brief.md'); t = open(p, encoding='utf-8').read()
        open(p, 'w', encoding='utf-8').write(t + "2. the harbourmaster's lantern\n")
        self.assertEqual([m['point'] for m in cards.missing_points(Story(self.f), '008')], [2])
        self.assertEqual(cards.missing_points(Story(FIX), '008'), [])

class Record(Copy):
    def test_clean_story_has_no_conflicts(self):                   # V048
        self.assertEqual(self.must(), [])
    def test_each_kind_is_caught(self):                            # V049: one plant of each kind the record check claims
        plants = [('scene', '001', 'not here', 'COLE: Morning.'), ('rec', '002', 'dead', 'dies: COLE'), ('time', '002', 'travel'),
                  ('rec', '003', 'object', 'has: TAM takes LETTER from COLE'), ('rec', '004', 'fact changed', 'fact F6: ben.age = 14'),
                  ('rec', '004', 'knowledge', 'shows: BEN F4'), ('rec', '005', 'knowledge', 'unaware: COLE F3'),
                  ('rec', '006', 'pay-off', 'payoff S11: nothing')]
        for kind, sc, want, *line in plants:
            self.setUp()
            if kind == 'scene': self.scene_add(sc, line[0])
            elif kind == 'rec': self.rec_add(sc, line[0])
            else:
                p = os.path.join(self.f, 'record.txt'); t = open(p, encoding='utf-8').read()
                open(p, 'w', encoding='utf-8').write(t.replace('scene 002 | day 1 12:00', 'scene 002 | day 1 09:00'))
            s = Story(self.f); _, p = record.replay(s)          # the record replay itself must name the kind
            self.assertIn(want, [x['kind'] for x in p if x['must']], (kind, sc, line))
    def test_a_false_claim_is_not_a_contradiction(self):           # V050
        self.rec_add('007', 'claims: COLE F4 (false) -- says the priest wrote it')
        self.assertEqual(self.must(), [])
    def test_changed_fact_with_reason_is_fine(self):               # V051
        self.rec_add('010', 'fact F6: cole.boat = nothing (changed: he sold the Wren)')
        self.assertEqual(self.must(), [])
    def test_brief_against_record(self):                           # V052: before writing
        p = os.path.join(self.f, 'scenes', '007.brief.md'); t = open(p, encoding='utf-8').read()
        open(p, 'w', encoding='utf-8').write(t.replace('Uses facts: ', 'Uses facts: COLE F4').replace('Uses objects: ', 'Uses objects: KEY'))
        probs, slice_ = record.check_brief(Story(self.f), '007')
        self.assertEqual(sorted(x['kind'] for x in probs if x['must']), ['knowledge', 'object'])
        self.assertTrue(slice_)

class RecordAsWritersWriteIt(Copy):
    """Fixes from trial T1 (4 Dec): the record lines a real writer produced, read as meant."""
    def probs(self):
        _, p = record.replay(Story(self.f)); return p
    def test_note_after_dashes_on_has_line(self):                  # V068
        self.rec_add('004', 'has: BEN holds SPADE -- leaning by the door')
        st, p = record.replay(Story(self.f))
        self.assertNotIn('format', [x['kind'] for x in p]); self.assertEqual(st.holder.get('SPADE'), 'BEN')
    def test_first_appearance_is_a_record_gap_not_a_conflict(self): # V069
        self.rec_add('004', 'has: BEN drops PAIL')
        p = self.probs()
        self.assertTrue(any('PAIL first appears' in x['text'] and not x['must'] for x in p))
        self.assertEqual([x for x in p if x['must']], [])
        self.rec_add('005', 'has: COLE takes PAIL from ANNA')    # after that, a wrong hand-over is still a conflict
        self.assertIn('object', [x['kind'] for x in self.probs() if x['must']])
    def test_knows_line_with_several_names(self):                  # V070
        self.rec_add('004', 'knows: TAM, COLE F4 -- Anna told them')
        self.rec_add('005', 'shows: COLE F4')
        self.assertEqual([x for x in self.probs() if x['kind'] == 'knowledge'], [])
    def test_a_claim_can_be_heard(self):                           # V071
        self.rec_add('004', 'claims: BEN F77 (unknown) -- says the mill wheel was cracked')
        self.rec_add('005', 'knows: COLE F77 -- heard Ben say it')
        self.assertNotIn('unknown fact', [x['kind'] for x in self.probs()])

class BriefNone(Copy):
    def test_none_means_no_objects(self):                           # V074: Hesk story, 4 Dec
        from characterguard.story import read_brief
        self.assertEqual(read_brief("Uses objects: none\nUses facts:\n")['objects'], [])
        self.assertEqual(read_brief("Uses objects: KEY, none\n")['objects'], ['KEY'])

class ActionBeats(Copy):
    def test_beat_heavy_narration_is_noted(self):                   # V075: owner's reader, 4 Dec
        beats = ' '.join(f"NARRATION: Anna walks to the door. She opens it. He sits down. Ben looks at the fire." for _ in range(4))
        calm = ' '.join("NARRATION: The kettle was old. Rain came in under the door. Anna thought of the mill, and of the letter, and of whether it was still in the drawer." for _ in range(4))
        for text, want in ((beats, True), (calm, False)):
            self.write('scenes/001.scene.txt', text.replace(' NARRATION:', '\nNARRATION:') + "\nANNA: Up.\nBEN: No.\n")
            notes = storykit.check_scene(Story(self.f), '001')['may']
            self.assertEqual(any(x.startswith('Narration: ') and 'start with a character' in x for x in notes), want, notes)

class Reveal(Copy):
    def test_tease_then_reveal_is_a_note(self):                     # V083: owner, 24 Dec; a note, never must or may
        self.write('scenes/001.scene.txt', "NARRATION: What really gave them away was the rain.\nANNA: The real problem is Ben.\nBEN: Rhythm gave it away.\n")
        r = storykit.check_scene(Story(self.f), '001')
        got = [x for x in r['info'] if 'Say the point first' in x]
        self.assertEqual(len(got), 2, r['info'])
        self.assertTrue(any('narration' in x for x in got)); self.assertTrue(any('ANNA' in x for x in got))
        self.assertFalse(any('Say the point first' in x for x in r['must'] + r['may']))

class Devices(Copy):
    def test_repeated_devices_reach_the_report(self):              # V076: owner's reader, 4 Dec
        heavy = ("Let him rest. Let him have it. She looked and knew. Then she could, all at once. " * 3 + "The rain came. ") * 1
        self.assertTrue(storykit.devices(heavy * 60)['flag'])
        plain = "The rain came down on the mill roof and Ben carried the sacks in two at a time. " * 120
        self.assertFalse(storykit.devices(plain)['flag'])
        self.write('scenes/001.scene.txt', ''.join(f"NARRATION: {s}\n" for s in (heavy * 30).split('. ') if s))
        self.assertIn('## Repeated devices', storykit.report(Story(self.f)))

class NoCard(Copy):
    def test_speaker_without_a_card_is_named(self):                # V072: trial T1, half a cast went unnoticed
        self.assertFalse(any('has no card' in x for x in storykit.check_scene(Story(self.f), '001')['may']))
        os.remove(os.path.join(self.f, 'cast', 'BEN.md'))
        r = storykit.check_scene(Story(self.f), '001')
        self.assertTrue(any(x.startswith('BEN speaks here but has no card') for x in r['may']), r['may'])

class EndPass(Copy):
    def test_unpaid_unused_vanished(self):                         # V053
        p = os.path.join(self.f, 'record.txt'); t = open(p, encoding='utf-8').read()
        t = t.replace('payoff S7: Ben\'s cough is better\n', '') + 'has: COLE holds LANTERN\n'
        open(p, 'w', encoding='utf-8').write(t)
        e = record.end_pass(Story(self.f))
        self.assertEqual([u[0] for u in e['unpaid']], ['S7'])
        self.assertIn('LANTERN', [o for o, _ in e['unused_objects']])
        clean = record.end_pass(Story(FIX))
        self.assertEqual((clean['unpaid'], clean['unused_objects'], clean['vanished']), ([], [], []))
    def test_ten_list(self):                                       # V054: set-ups due soon, characters unseen
        self.rec_add('012', 'setup S11: the bell | due 015')
        t = record.ten_list(Story(self.f))
        self.assertEqual([d[0] for d in t['due']], ['S11'])

class Casting(Copy):
    def test_grid(self):                                           # V055
        g = casting.grid_report(Story(FIX))
        self.assertEqual(g['close_pairs'], [('ANNA', 'TAM', 1)]); self.assertEqual(g['bad_values'], [])
        self.assertEqual(casting.name_lookalikes(['ANNA', 'ANNE', 'COLE']), [('ANNA', 'ANNE')])
    def test_audition_report(self):                                # V056
        os.makedirs(os.path.join(self.f, 'cast', 'auditions'), exist_ok=True)
        aud = '\n'.join(f"// {i}\nBEN: You know what, indeed I won't. You know what, it's not fair, it's just mean.\nANNA: Go on." for i in range(7))
        self.write('cast/auditions/BEN.A.txt', aud)
        r = casting.audition_report(Story(self.f), 'BEN')[0]
        self.assertEqual(r['never'], ['indeed']); self.assertTrue(r['tics']); self.assertTrue(r['habits'])
    def test_voice_and_sound_alike_off_by_default(self):           # V057: they failed their tests (V1, S1)
        st = Story(os.path.join(kit.STORY))
        self.assertFalse(st.on('voice_check')); self.assertFalse(st.on('sound_alike'))
        self.assertTrue(st.on('record_checks')); self.assertTrue(st.on('card_rules'))

class Phrases(Copy):
    def test_phrase_list_and_habits_by_speaker(self):              # V058
        self.scene_add('004', "BEN: It's a tapestry of dogs. It's not the dog, it's the fox.")
        r = storykit.check_scene(Story(self.f), '004')
        self.assertTrue(any('tapestry' in x for x in r['may'])); self.assertTrue(any('AI habit' in x for x in r['may']))
    def test_switch_off_means_silent(self):                        # V059: each check obeys settings.txt
        self.scene_add('004', "BEN: Indeed, a tapestry.")
        p = os.path.join(self.f, 'settings.txt'); t = open(p, encoding='utf-8').read()
        open(p, 'w', encoding='utf-8').write(re.sub(r"= on", "= off", t))
        r = storykit.check_scene(Story(self.f), '004')
        self.assertEqual((r['must'], r['may']), ([], []))
    def test_echoes(self):                                         # V060
        self.assertIn('dogs come back', [e['phrase'] for e in phrases.echoes(Story(FIX))])
    def test_groups_credit(self):                                  # V061: copied lists keep their credit
        doc = phrases.__doc__ + open(os.path.join(ROOT, 'CREDITS.md'), encoding='utf-8').read()
        self.assertIn('Eric W. Tramel', doc); self.assertIn('slop-guard', doc)

class Critic(Copy):
    GOOD = "Scene 004 critic notes\n" + ''.join(f"{i}. fine\n" for i in range(1, 17)) + "Spots to look at (at most five): none\n"
    def test_good_notes_pass(self):                                # V062
        self.write('notes/004.critic.md', self.GOOD)
        self.assertEqual(storykit.check_critic(Story(self.f), '004'), [])
    def test_bad_notes_fail(self):                                 # V063: score, advice, fake quote, too many, missing
        for bad in (self.GOOD + "Overall: 7/10\n", self.GOOD.replace('3. fine', '3. "Eat." -- change it to something warmer.'),
                    self.GOOD.replace('3. fine', '3. "The ship is sinking." -- never said'),
                    self.GOOD.replace('none', '1, 2, 3, 4, 5, 6'), self.GOOD.replace('9. fine\n', '')):
            self.write('notes/004.critic.md', bad)
            self.assertTrue(storykit.check_critic(Story(self.f), '004'), bad[-80:])
    def test_revised_away_quote_needs_the_log(self):               # V073: Hesk story, 4 Dec
        self.write('notes/004.critic.md', self.GOOD.replace('3. fine', '3. "The ship is sinking." -- says the plot'))
        self.write('notes/004.log.md', "Round 1\n- 3: cut.\n")
        self.assertTrue(storykit.check_critic(Story(self.f), '004'))          # the log doesn't quote it: still a fake
        self.write('notes/004.log.md', "Round 1\n- 3: Before: \"The ship is sinking.\" After: cut.\n")
        self.assertEqual(storykit.check_critic(Story(self.f), '004'), [])
    def test_one_round_only(self):                                 # V064
        self.write('notes/004.log.md', "Round 1\n- changed x\n")
        self.assertEqual(storykit.check_log(Story(self.f), '004'), [])
        self.write('notes/004.log.md', "Round 1\n- changed x\nRound 2\n- changed y\n")
        self.assertTrue(storykit.check_log(Story(self.f), '004'))

class Export(Copy):
    def test_every_format_reads_back_the_same(self):               # V065
        st = Story(FIX); want = [(w.upper(), t) for _, w, t in storykit.story_rows(st)]
        for fmt in storykit.FORMATS:
            p = os.path.join(self.tmp, 'story' + storykit.EXT[fmt])
            with open(p, 'w', encoding='utf-8', newline='') as fh: fh.write(storykit.export(st, fmt))
            got = [(readers.same_name(w), t) for w, t, _ in readers.read_script(p)]
            self.assertEqual(got, want, fmt)

class Report(Copy):
    def test_report_lists_and_admits_limits(self):                 # V066
        p = os.path.join(self.f, 'record.txt'); t = open(p, encoding='utf-8').read()
        open(p, 'w', encoding='utf-8').write(t.replace('payoff S7: Ben\'s cough is better\n', ''))
        with redirect_stdout(io.StringIO()): self.assertEqual(kit.main(['report', self.f]), 0)
        r = open(os.path.join(self.f, 'story_report.md'), encoding='utf-8').read()
        self.assertIn('S7', r); self.assertIn("can't tell whether the story is good", r.replace('\n', ' '))
        self.assertIn('No check measures whether the story is good or reads as human', r)
        self.assertNotRegex(r.lower(), r"\bscore\b|reads human|passes as human")

class Commands(Copy):
    def test_exit_codes(self):                                     # V067
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(kit.main(['brief', FIX, '003']), 0)
            self.assertEqual(kit.main(['grid', FIX]), 1)
            self.assertEqual(kit.main(['ten', FIX]), 0)
            self.assertEqual(kit.main(['check', os.path.join(self.tmp, 'nope'), '001']), 2)
            self.assertEqual(kit.main(['export', self.f, 'pdf']), 2)
            self.assertEqual(kit.main(['check', self.f]), 2)

if __name__ == '__main__': unittest.main()
