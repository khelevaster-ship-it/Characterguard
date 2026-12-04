"""G1 from PASSLINES_v0.4.md: each phrase-rule group's rate on modern human text (and, for comparison, recent model text).
  python evidence/v0.4/phrase_g1.py DATA_FOLDER   (the folder holding test.parquet, as for habits_calibration.py)
Needs pandas and pyarrow (the kit does not)."""
import os, re, sys, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from characterguard import phrases
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from habits_calibration import RECENT
d = pd.read_parquet(os.path.join(sys.argv[1], 'test.parquet'))
d = d[(d.attack == 'none') & (d.language == 'en')]
d['words'] = d.text.map(lambda t: len(re.findall(r"[A-Za-z]+", t)))
d = d[d.words >= 150]
for name, grp in (('human', d[d.label_text == 'human']), ('recent models', d[d.generator_model.isin(RECENT)])):
    W = grp.words.sum()
    for g in phrases.GROUPS:
        hits = sum(len(phrases.find(t, groups=[g])) for t in grp.text)
        rate = 1000 * hits / W
        verdict = ('ON' if rate <= 1.0 else 'OFF') if name == 'human' else ''
        print(f"{name:14s} {g:16s} {rate:6.2f} per 1,000 words  {verdict}")
