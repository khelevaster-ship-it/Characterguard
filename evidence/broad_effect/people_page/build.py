"""The blind reading page for people (PASSLINES_people_pilot.md).
  python evidence/broad_effect/people_page/build.py STORY_DIR SITE_DIR KEY_FILE      openings, in a hidden order, beside index.html
  python evidence/broad_effect/people_page/build.py count ANSWERS_FILE KEY_FILE     the messages readers sent back, pasted into one file
Version names never reach the page: each text is only x or y, and KEY_FILE says which is which."""
import hashlib, json, os, random, re, shutil, statistics as s, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MIN_WORDS, MIN_SECONDS = 400, 60

def opening(t):
    out, n = [], 0
    for p in [x.strip() for x in re.split(r"\n+", t) if x.strip()]:
        out.append(p); n += len(p.split())
        if n >= MIN_WORDS: break
    return '\n'.join(out)

def build(stories, site, key):
    r = random.SystemRandom(); os.makedirs(site, exist_ok=True); data, k = [], {}
    for p in json.load(open(os.path.join(HERE, '..', 'packets.json'), encoding='utf-8')):
        v = ['kit', 'lookalike']; r.shuffle(v); k[p['id']] = dict(zip('xy', v))
        data.append({'id': p['id'], 'kind': p['kind'], **{a: opening(open(os.path.join(stories, b, p['id'] + '.1.txt'), encoding='utf-8').read()) for a, b in k[p['id']].items()}})
    json.dump(data, open(os.path.join(site, 'scenes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(k, open(key, 'w'), indent=0, sort_keys=True); shutil.copy(os.path.join(HERE, 'index.html'), site)
    w = [len(d[a].split()) for d in data for a in 'xy']; print(len(data), 'pairs; words', min(w), s.median(w), max(w), '; key sha256', hashlib.sha256(open(key, 'rb').read()).hexdigest())

def count(answers, key):
    K = json.load(open(key)); rows, seen = [], set()
    for rid, freq, codes in re.findall(r"CG1 (\w{4}) ([123]) ((?:\d\d[xy]{4}\d+ ?)+)", open(answers, encoding='utf-8').read()):
        for q, first, a, b, c, sec in re.findall(r"(\d\d)([xy])([xy])([xy])([xy])(\d+)", codes):
            if (rid, q) in seen: continue
            seen.add((rid, q)); m = K['P' + q]; rows.append(dict(reader=rid, first=m[first], sec=int(sec), KEEP=m[a], NATURAL=m[b], SPEAKERS=m[c]))
    slow = [x for x in rows if x['sec'] >= MIN_SECONDS]
    for name, R in (('counted (60 seconds or more a pair)', slow), ('every answer', rows)):
        ids = sorted({x['reader'] for x in R}); print(name, len(R), 'judgments,', len(ids), 'readers')
        for q in ('KEEP', 'NATURAL', 'SPEAKERS') if R else ():
            by = {i: [x[q] == 'kit' for x in R if x['reader'] == i] for i in ids}; r = random.Random(1); boot = []
            for _ in range(5000): z = [v for i in r.choices(ids, k=len(ids)) for v in by[i]]; boot.append(s.mean(z))
            boot.sort(); print('  %-9s kit chosen %.0f%% (95%% range %.0f to %.0f, by reader)' % (q, 100 * s.mean(v for b in by.values() for v in b), 100 * boot[125], 100 * boot[4874]))
        if R: print('  shown first chosen for KEEP: %.0f%%' % (100 * s.mean(x['KEEP'] == x['first'] for x in R)))

if __name__ == '__main__': count(*sys.argv[2:]) if sys.argv[1] == 'count' else build(*sys.argv[1:])
