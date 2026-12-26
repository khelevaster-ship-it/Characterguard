"""How the tease-then-reveal flag line was set and tested (RESULTS_v0.5_reveal.md). Same data and groups as
habits_calibration.py (needs pandas and pyarrow; the tool itself does not).
Run: python evidence/reveal_calibration.py train DATA_FOLDER, then (once, after freezing): ... test DATA_FOLDER"""
import sys, os
import pandas as pd, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from characterguard import habits as h
RECENT = {'claude-haiku-4.5','claude-sonnet-4-20250514','gpt-4.1-2025-04-14','gpt-5-nano','gpt-4o','gpt4o','gemini-2.5-flash',
          'deepseek-v3','qwen-max','llama3-8b','llama3-70b','meta-llama/Llama-3.3-70B-Instruct-Turbo','gemma2-9b-it'}  # as habits_calibration.py
DATA = sys.argv[2] if len(sys.argv) > 2 else '.'
def load(split):
    d = pd.read_parquet(os.path.join(DATA, f'{split}.parquet'))
    d = d[(d.attack == 'none') & (d.language == 'en')].copy()
    d['group'] = np.where(d.label_text == 'human', 'human', np.where(d.generator_model.isin(RECENT), 'recent', 'older'))
    d['words'] = [h.words(t) for t in d.text]
    d = d[d.words >= h.MIN_WORDS].copy()
    d['hits'] = [h.find_reveals(t) for t in d.text]
    for k, f in (('all', lambda x: True), ('short', lambda x: x['kind'] != 'question' and x['short']),
                 ('long', lambda x: x['kind'] != 'question' and not x['short']), ('question', lambda x: x['kind'] == 'question')):
        d['n_' + k] = [sum(1 for x in hs if f(x)) for hs in d.hits]
    d['rate'] = 1000 * d.n_all / d.words
    return d
if __name__ == '__main__':
    split = sys.argv[1]; d = load(split)
    print(d.group.value_counts().to_dict())
    for g in ('human', 'recent', 'older'):
        x = d[d.group == g]; w = x.words.sum()
        print(g, ' | '.join(f"{k} {1000 * x['n_' + k].sum() / w:.3f} per 1,000, {100 * (x['n_' + k] > 0).mean():.1f}% of texts"
                            for k in ('all', 'short', 'long', 'question')))
    hu = d[d.group == 'human']
    if split == 'train':
        p95 = hu.rate.quantile(.95); print('human rate p95', p95, '| share of human texts with any hit', (hu.rate > 0).mean())
    else:
        for g in ('human', 'recent', 'older'):
            x = d[d.group == g]; print(g, 'flagged (rate >', h.REVEAL_RATE, '):', f"{100 * (x.rate > h.REVEAL_RATE).mean():.1f}%")
        print('by domain, human flagged:', hu.groupby('domain').rate.apply(lambda r: round(100 * (r > h.REVEAL_RATE).mean(), 1)).to_dict())
