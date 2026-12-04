"""Checks that guard the story-writing kit (v0.4, step 2: files only). Each was proven by breaking its feature on purpose;
the failures are recorded in evidence/RESULTS_v0.4_step2.md. Run: python -m unittest discover tests"""
import io, os, re, shutil, sys, tempfile, unittest
from contextlib import redirect_stdout, redirect_stderr
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
from characterguard import kit

GUIDE = open(os.path.join(ROOT, 'AGENT_WRITE.md'), encoding='utf-8').read()

class KitNew(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.tmp)
        self.folder = os.path.join(self.tmp, 'my_story')
    def test_folder_has_every_file_the_guide_names(self):          # V034
        made = kit.new(self.folder, 'The Ferry')
        tree = GUIDE.split('It makes:')[1].split('Read `')[0]
        named = [m for m in re.findall(r'^\s+([\w/]+\.(?:md|txt)|[a-z]+/)\s', tree, re.M)]
        self.assertGreaterEqual(len(named), 6, named)
        for n in named:
            self.assertTrue(os.path.exists(os.path.join(self.folder, n)), n)
        self.assertIn('scenes/_TEMPLATE.brief.md', made); self.assertIn('cast/_TEMPLATE.md', made)
    def test_title_goes_in_the_bible(self):                        # V035
        kit.new(self.folder, 'The Ferry')
        self.assertTrue(open(os.path.join(self.folder, 'bible.md'), encoding='utf-8').read().startswith('# The Ferry\n'))
    def test_never_overwrites(self):                               # V036: a folder with anything in it is refused
        os.makedirs(self.folder); open(os.path.join(self.folder, 'mine.txt'), 'w').write('keep me')
        with self.assertRaises(FileExistsError): kit.new(self.folder, 'X')
        self.assertEqual(open(os.path.join(self.folder, 'mine.txt')).read(), 'keep me')
        with redirect_stderr(io.StringIO()): self.assertEqual(kit.main(['new', self.folder, 'X']), 2)
        empty = os.path.join(self.tmp, 'empty'); os.makedirs(empty)
        with redirect_stdout(io.StringIO()): self.assertEqual(kit.main(['new', empty, 'Y']), 0)

class KitFiles(unittest.TestCase):
    def test_guides_the_writing_guide_names_exist(self):           # V037
        for g in re.findall(r'characterguard/kit_files/(\w+\.md)', GUIDE):
            self.assertTrue(os.path.exists(os.path.join(kit.FILES, g)), g)
        self.assertEqual(set(re.findall(r'characterguard/kit_files/(\w+\.md)', GUIDE)) | {'CRITIC.md'}, set(kit.GUIDES))
    def test_no_always_says_list(self):                            # V038: pet phrases get stuffed (fix-loop tests, Nov)
        card = open(os.path.join(kit.STORY, 'cast', '_TEMPLATE.md'), encoding='utf-8').read()
        self.assertIn('Never:', card); self.assertNotRegex(card.lower(), r'always says|catchphrase:|signature phrase')
    def test_critic_gives_no_score(self):                          # V039: the critic quotes lines and never scores
        c = open(os.path.join(kit.FILES, 'CRITIC.md'), encoding='utf-8').read().lower()
        self.assertIn('no score', c); self.assertIn('at most five', c); self.assertNotRegex(c, r'rate (it|the scene)|out of 10|/10|score:')
    def test_one_revise_round(self):                               # V040
        self.assertIn('Revise once, then stop', GUIDE); self.assertIn('Never do a second round', GUIDE)
    def test_no_detector_or_human_claims(self):                    # V041: nothing claims to pass as human or beat a detector
        for path in [os.path.join(ROOT, 'AGENT_WRITE.md'), os.path.join(ROOT, 'README.md')] + \
                    [os.path.join(kit.FILES, g) for g in kit.GUIDES]:
            t = open(path, encoding='utf-8').read().lower()
            for claim in ('passes as human', 'undetectable', 'beats ai detectors', 'bypass', 'fool detectors', 'good writing guaranteed'):
                self.assertNotIn(claim, t, f"{os.path.basename(path)}: {claim}")
    def test_record_template_names_every_entry_kind(self):         # V042: the format later code checks will read
        r = open(os.path.join(kit.STORY, 'record.txt'), encoding='utf-8').read()
        for kind in ('scene ', 'here:', 'fact F', 'knows:', 'shows:', 'has:', 'claims:', 'leaves:', 'dies:', 'setup S', 'payoff S'):
            self.assertIn('# ' + kind, r, kind)

if __name__ == '__main__': unittest.main()
