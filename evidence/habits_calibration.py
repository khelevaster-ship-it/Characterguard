"""How the AI habits flag lines were set and tested (RESULTS_v0.3.md). Needs pandas and pyarrow (the tool itself does not).
Data: https://huggingface.co/datasets/acmc/multi_domain_ai_human_text, files data/small_train-00000-of-00001.parquet
(saved as train.parquet) and data/test-00000-of-00001.parquet (saved as test.parquet).
Run: python evidence/habits_calibration.py train DATA_FOLDER, then: python evidence/habits_calibration.py test DATA_FOLDER"""
import sys, pandas as pd, numpy as np
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = sys.argv[2] if len(sys.argv) > 2 else '.'   # folder holding train.parquet and test.parquet
from characterguard import habits as h
RECENT = {'claude-haiku-4.5','claude-sonnet-4-20250514','gpt-4.1-2025-04-14','gpt-5-nano','gpt-4o','gpt4o','gemini-2.5-flash',
          'deepseek-v3','qwen-max','llama3-8b','llama3-70b','meta-llama/Llama-3.3-70B-Instruct-Turbo','gemma2-9b-it'}
def load(split):
    d = pd.read_parquet(os.path.join(DATA, f'{split}.parquet'))
    d = d[(d.attack == 'none') & (d.language == 'en')].copy()
    d['group'] = np.where(d.label_text == 'human', 'human', np.where(d.generator_model.isin(RECENT), 'recent', 'older'))
    r = [h.check(t) for t in d.text]
    d['words'] = [x['words'] for x in r]; d['rate'] = [x['rate'] for x in r]
    d['para'] = [x['para_spread'] for x in r]; d['sent'] = [x['sent_spread'] for x in r]
    return d[d.words >= h.MIN_WORDS]
if __name__ == '__main__':
    split = sys.argv[1]
    d = load(split); d.to_pickle(os.path.join(DATA, f'{split}.pkl'))
    print(d.groupby('group').agg(n=('rate','size'), rate_mean=('rate','mean'), rate_med=('rate','median'), any_hit=('rate', lambda x:(x>0).mean())))
    if split == 'train':
        hu = d[d.group=='human']
        print('rate p95', hu.rate.quantile(.95), 'p97.5', hu.rate.quantile(.975))
        print('para p5', hu.para.dropna().quantile(.05), 'n', hu.para.notna().sum())
        print('sent p5', hu.sent.dropna().quantile(.05), 'n', hu.sent.notna().sum())
        for g in ['human','recent','older']:
            x=d[d.group==g]; print(g, 'para med', x.para.median(), 'sent med', x.sent.median())
