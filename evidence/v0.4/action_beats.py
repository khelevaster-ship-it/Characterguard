"""Action beats in narration (NB1, 4 Dec 2026): share of narration sentences that open with he/she/... or a name.
Line 0.57 = the highest 90th-percentile 60-sentence window in 10 Gutenberg novels (768 1260 145 1400 158 1342 36 2701 98 174);
held-out 6 novels (1661 2554 84 514 4300 345), 30-sentence windows over the line: 26 of 1,498 (1.7%).
AI-written scenes (trial T1 arms A, B, C and the Hesk story draft 1): 17 of 22 over. See RESULTS_v0.4.md."""
import collections
import re,sys,glob,statistics
PR=r"(He|She|They|I|We|His|Her|Their|It)\b"
def narr_sents(text):
    text=re.sub(r'[“"][^”"]{0,600}[”"]',' ',text)
    text=re.sub(r'\s+',' ',text)
    return [s for s in re.split(r'(?<=[.!?])\s+',text) if len(s.split())>=3]
def share(ss,names=()):
    pat=re.compile(r"(?:%s|%s)\b"%(PR[1:-3], '|'.join(map(re.escape,names)) or 'ZZZZ'))
    return sum(1 for s in ss if pat.match(s))/max(1,len(ss))
if __name__=='__main__':
    for f in sorted(glob.glob('*.txt')):
        t=open(f,encoding='utf-8',errors='ignore').read()
        a=t.find('*** START'); b=t.find('*** END'); t=t[a:b]
        ss=narr_sents(t)
        w=[share(ss[i:i+60]) for i in range(0,len(ss)-60,60)]
        print(f, t[:200].split('\n')[0][:0], len(ss), round(share(ss),2), 'p90 window', round(sorted(w)[int(len(w)*.9)],2), 'max', round(max(w),2))
def names_of(t):
    caps=collections.Counter(re.findall(r"(?<=[a-z,;] )([A-Z][a-z]{2,})\b",t))
    low=collections.Counter(w.capitalize() for w in re.findall(r"\b([a-z]{3,})\b",t))
    return [w for w,c in caps.most_common(60) if c>=40 and low[w]<c*0.05][:15]
