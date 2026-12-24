"""The kit's scene check, the critic's form check (step 10), the one-round revise log (step 11), the story report and the
five exporters (step 12). Everything prints notes; nothing prints a score. AI-made (Claude), 2026."""
import csv, io, json, os, re
from . import cards, record, phrases, casting, habits
from .story import Story, speech, narration

CRITIC_QUESTIONS = 16

# ---------- one scene ----------

def check_scene(story, sc):
    """Every switched-on check for one scene. Returns {'must': [...], 'may': [...], 'info': [...]} of plain sentences."""
    rows = story.scenes.get(sc)
    out = {'must': [], 'may': [], 'info': []}
    if rows is None:
        out['must'].append(f"No scene file scenes/{sc}.scene.txt."); return out
    if story.on('record_checks'):
        _, probs = record.replay(story)
        for p in probs:
            if p['scene'] == sc: (out['must'] if p['must'] else out['may']).append(f"Record: {p['text']}.")
    if story.on('card_rules'):
        for who in sorted({w for w, _, _ in rows if w != 'NARRATION'} - set(story.cards)):
            # trial T1: a cut-off setup left two speakers with no card and nothing said so
            out['may'].append(f"{who} speaks here but has no card in cast/. Write one (the minor template will do) so the "
                              f"checks and the critic know how {who} talks.")
        for h in cards.never_words(story, sc):
            out['must'].append(f"Row {h['row']}: {h['who']} says \"{h['word']}\", which is on their Never list: \"{h['line']}\"")
        for h in cards.copied_lines(story, sc):
            out['may'].append(f"Row {h['row']}: {h['who']}'s line repeats {h['from']} word for word: \"{h['line']}\"")
        for h in cards.missing_points(story, sc):
            out['may'].append(f"Brief point {h['point']} (\"{h['text']}\") may be missing: none of its key words is in the scene. Read for it.")
    if story.on('ai_habits'):
        for who, hits in phrases.habits_by_speaker(rows).items():
            card = story.cards.get(who)
            if card and card.argues_by_contrast: continue
            for h in hits:
                out['may'].append(f"Row {h['row']}: {who} uses \"{h['kind']}\" (an AI habit; say the second half plainly unless they argue this way): \"{h['sentence']}\"")
        nar = ' '.join(l for _, l, _ in narration(rows))
        b = action_beats(nar, story.cards)
        if b and b[2]:
            out['may'].append(f"Narration: {b[0]} of {b[1]} sentences start with a character's name or he/she ({b[0] / b[1]:.0%}). "
                              f"In 16 novels it is about 1 in 3, and a scene-sized stretch passes {BEATS_LINE:.0%} under 2% of the "
                              "time. Let the viewpoint character notice, think and remember; cut beats that only move people.")
        for who, line, n in rows:   # tease-then-reveal: missed its pass line (RESULTS_v0.5_reveal.md), so a note only
            for h in habits.find_reveals(line):
                out['info'].append(f"Row {n}: {'narration' if who == 'NARRATION' else who}: \"{h['sentence']}\" "
                                   f"{habits.REVEAL_ADVICE} (Unless this character talks that way on purpose.)")
        if nar:
            r = habits.check(nar)
            if r['sent_flag']: out['may'].append("Narration sentences are unusually even in length.")
            for h in r['hits']: out['may'].append(f"Narration uses \"{h['kind']}\": \"{h['sentence']}\"")
    if story.on('phrase_list'):
        for h in phrases.scene_hits(rows):
            out['may'].append(f"Row {h['row']}: \"{h['words']}\" ({h['group']}), a word writing AIs over-use.")
    if story.on('voice_check'):
        for v in casting.voice_check(story, sc):
            if v['flag']:
                out['info'].append(f"{v['who']}'s lines here sit closer to {v['nearer']} than to their own kept lines. "
                                   f"Reread {v['who']}'s approved lines. (This check failed its test; a note only.)")
    out['info'].append("Not judged by the voice check: " + ', '.join(sorted(n for n, c in story.cards.items() if c.minor)) + " (minor)."
                       if any(c.minor for c in story.cards.values()) else '')
    out['info'] = [x for x in out['info'] if x]
    return out

# ---------- action beats in narration (owner's reader, 4 Dec: "he does that, she does this") ----------
BEATS_LINE, BEATS_MIN = 0.57, 12      # the line: the highest 90th-percentile window in 10 novels; held-out 6 novels 1.7%

def action_beats(text, cards):
    """(beats, sentences, over_line) for narration text: sentences that open with he/she/they/it/I/we/his/her/their
    or a cast name. None when there are fewer than BEATS_MIN sentences."""
    names = sorted({n.title() for n in cards} | {n for n in cards}, key=len, reverse=True)
    starts = re.compile(r"(?:He|She|They|It|I|We|His|Her|Their" + ''.join('|' + re.escape(n) for n in names) + r")\b")
    sents = [x for x in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", ' ', text)) if len(x.split()) >= 3]
    if len(sents) < BEATS_MIN: return None
    n = sum(1 for x in sents if starts.match(x.strip()))
    return n, len(sents), n / len(sents) > BEATS_LINE

# ---------- repeated devices across a story (owner's reader, 4 Dec: "doubled phrases", "and knew") ----------
DEVICE_LINE, DEVICE_MIN_WORDS = 1.75, 1500   # per 1,000 words; the highest 90th-percentile 2,800-word window in 10
                                             # novels; 6 held-out novels pass it in 2.0% of windows (RESULTS_v0.4.md)
REALISE = re.compile(r"\b(?:and|then)\s+(?:she|he|they|i)?\s*(?:knew|understood|realised|realized|saw that)\b|"
                     r"\bfound (?:that )?(?:she|he|they|i) (?:did not|didn't|could not|couldn't|was|had)\b|\ball at once\b|"
                     r"\bthen (?:she|he|they|i) could\b", re.I)

def devices(text):
    """Doubled sentence openings, sentences that end as they began, and tidy realisations, per 1,000 words, with
    examples. Story-level only: a single scene is too short to say anything."""
    ss = [x for x in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", ' ', text)) if x.strip()]
    words = lambda x: re.findall(r"[a-z']+", x.lower())
    n = len(words(text))
    ex = []
    for a, b in zip(ss, ss[1:]):
        wa, wb = words(a), words(b)
        if len(wa) >= 2 and len(wb) >= 2 and wa[:2] == wb[:2] and wa[0] not in ('the', 'she', 'he', 'it', 'i', 'they', 'and', 'but', 'a'):
            ex.append(a + ' ' + b)
    ex += [x for x in ss if len(words(x)) >= 5 and words(x)[:2] == words(x)[-2:]]
    ex += [m.group(0) for m in REALISE.finditer(text)]
    rate = len(ex) * 1000 / n if n else 0.0
    return {'words': n, 'rate': rate, 'examples': ex, 'flag': n >= DEVICE_MIN_WORDS and rate > DEVICE_LINE}

# ---------- the critic's notes (form only) ----------

ADVICE = re.compile(r"\b(?:instead,? (?:say|write|try)|change (?:it|this|the line) to|rewrite (?:it|this) as|replace (?:it|this) with|could read|try:)", re.I)
SCORE = re.compile(r"\b\d+\s*(?:/|out of)\s*\d+\b|\bscore\b|\brating\b|\bgrade\b|\b\d+\s*%", re.I)

def check_critic(story, sc):
    """The form of notes/NNN.critic.md: every question answered, at most five quoted spots, quotes really in the scene,
    no score, no suggested wording. Returns a list of problems (empty = fine)."""
    p = story.note_path(sc, 'critic')
    if not os.path.exists(p): return [f"No critic notes at notes/{sc}.critic.md."]
    text = open(p, encoding='utf-8').read()
    out = []
    nums = {int(m.group(1)) for m in re.finditer(r"^\s*(\d+)\.", text, re.M)}
    missing = [n for n in range(1, CRITIC_QUESTIONS + 1) if n not in nums]
    if missing: out.append("Questions not answered: " + ', '.join(map(str, missing)) + ".")
    m = re.search(r"Spots to look at[^:]*:\s*(.*)$", text, re.M)
    spots = re.findall(r"\d+", m.group(1)) if m else []
    if len(spots) > 5: out.append(f"{len(spots)} spots listed; at most five.")
    scene_text = ' '.join(l for _, l, _ in story.scenes.get(sc, [])).lower()
    lp = story.note_path(sc, 'log')     # after the revise round a quoted line may be gone; the log must quote it then
    log_text = open(lp, encoding='utf-8').read() if os.path.exists(lp) else ''
    norm = lambda s: re.sub(r"[^a-z0-9' ]", '', s.lower().replace('’', "'"))
    for q in re.findall(r"[\"“]([^\"”]{4,})[\"”]", text):
        if norm(q).strip() and norm(q).strip() not in norm(scene_text) and norm(q).strip() not in norm(log_text):
            out.append(f"Quoted line not found in the scene: \"{q}\".")
    if SCORE.search(text): out.append("The notes give a score, grade or percentage. The critic never scores.")
    if ADVICE.search(text): out.append("The notes suggest new wording. The critic only quotes and says why.")
    return out

# ---------- the revise log (one round) ----------

def check_log(story, sc):
    p = story.note_path(sc, 'log')
    if not os.path.exists(p): return []
    text = open(p, encoding='utf-8').read()
    out = []
    rounds = re.findall(r"^\s*#*\s*Round\s+(\d+)", text, re.M | re.I)
    if not rounds: out.append(f"notes/{sc}.log.md doesn't start with 'Round 1'.")
    if any(r != '1' for r in rounds) or len(rounds) > 1:
        out.append(f"notes/{sc}.log.md has more than one revise round. There is only ever one; put what's left in notes/OPEN.md.")
    return out

# ---------- the story report ----------

def report(story):
    e = record.end_pass(story)
    ids = story.scene_ids()
    lines = [f"# Story report", "",
             "Made by CharacterGuard's story kit (AI-made). It lists known kinds of fault. It can't tell whether the story is "
             "good; only readers can. Each item is for you to mark: paid, unpaid, or dropped on purpose.", ""]
    openq = os.path.join(story.folder, 'notes', 'OPEN.md')
    if os.path.exists(openq):
        q = [l for l in open(openq, encoding='utf-8').read().splitlines()[2:] if l.strip()]
        lines += ["## Open questions for you (notes/OPEN.md)"] + (q or ["None."]) + [""]
    lines += ["## Set-ups with no pay-off"] + ([f"- {s}: {t} (made in scene {m}" + (f", due by {d})" if d else ")") for s, t, d, m, _ in e['unpaid']] or ["None."]) + [""]
    lines += ["## Objects named and never used again"] + ([f"- {o} (scene {s})" for o, s in e['unused_objects']] or ["None."]) + [""]
    lines += ["## Characters who wanted something and vanished"] + ([f"- {n}: last seen in scene {s}; wanted: {w}" for n, s, w in e['vanished']] or ["None."]) + [""]
    lines += ["## Impossible timings"] + ([f"- Scene {p['scene']}: {p['text']}" for p in e['timing']] or ["None."]) + [""]
    must = [(sc, x) for sc in ids for x in check_scene(story, sc)['must']]
    lines += ["## Must-fix notes still open"] + ([f"- Scene {sc}: {x}" for sc, x in must] or ["None."]) + [""]
    two = [(sc, x) for sc in ids for x in check_log(story, sc)]
    if two: lines += ["## Revise rounds"] + [f"- Scene {sc}: {x}" for sc, x in two] + [""]
    allt = ' '.join(l for sc in ids for _, l, _ in story.scenes.get(sc, []))
    dv = devices(allt) if story.on('ai_habits') else None
    if dv and dv['flag']:
        lines += ["## Repeated devices",
                  f"- {len(dv['examples'])} doubled openings, echoes and neat realisations in {dv['words']:,} words "
                  f"({dv['rate']:.1f} per 1,000; novels stay under {DEVICE_LINE} in 98% of stretches this long). Read these:"] + \
                 [f"  - \"{x}\"" for x in dv['examples'][:8]] + [""]
    minor = sorted(n for n, c in story.cards.items() if c.minor)
    off = [k for k in ('voice_check', 'sound_alike') if not story.on(k)]
    lines += ["## What was not checked",
              f"- Minor characters ({', '.join(minor) or 'none'}) are never judged by the voice check.",
              "- The record check only knows what was written into record.txt.",
              "- No check measures whether the story is good or reads as human."] + \
             ([f"- Off in settings.txt: {', '.join(off)} (these failed their tests; see evidence/RESULTS_v0.4.md)."] if off else []) + [""]
    return '\n'.join(lines)

# ---------- exporters ----------

FORMATS = ('csv', 'unreal', 'yarn', 'ink', 'script')

def story_rows(story, narration_too=False):
    out = []
    for sc in story.scene_ids():
        for who, line, _ in story.scenes.get(sc, []):
            if who == 'NARRATION' and not narration_too: continue
            out.append((sc, who.title(), line))
    return out

def export(story, fmt):
    """The story's spoken lines in a game tool's format, scene by scene. Narration is left out (game tools show it
    another way)."""
    rows = story_rows(story)
    if fmt == 'csv':
        b = io.StringIO(); w = csv.writer(b, lineterminator='\n'); w.writerow(['Scene', 'Speaker', 'Text'])
        for r in rows: w.writerow(r)
        return b.getvalue()
    if fmt == 'unreal':
        return json.dumps([{'Name': f"S{sc}_L{i:04d}", 'SpeakerName': who, 'DialogueText': t, 'Scene': sc}
                           for i, (sc, who, t) in enumerate(rows)], indent=1, ensure_ascii=False)
    if fmt == 'yarn':
        out, cur = [], None
        for i, (sc, who, t) in enumerate(rows):
            if sc != cur:
                if cur is not None: out.append('===')
                out += [f"title: Scene{sc}", '---']; cur = sc
            out.append(f"{who}: {t} #line:{i}")
        return '\n'.join(out + ['===']) + '\n'
    if fmt == 'ink':
        out, cur = [], None
        ids = []
        for sc, who, t in rows:
            if sc != cur:
                if cur is not None: out.append(f"-> scene_{sc}")
                out.append(f"=== scene_{sc} ==="); cur = sc; ids.append(sc)
            out.append(f"{who}: {t}")
        return '\n'.join(([f"-> scene_{ids[0]}"] if ids else []) + out + ['-> END']) + '\n'
    if fmt == 'script':
        out, cur = [], None
        for sc, who, t in rows:
            if sc != cur:
                if cur is not None: out.append('')
                cur = sc
            out.append(f"{who.upper()}: {t}")
        return '\n'.join(out) + '\n'
    raise ValueError(f"unknown format {fmt}; use one of {', '.join(FORMATS)}")

EXT = {'csv': '.csv', 'unreal': '_unreal.json', 'yarn': '.yarn', 'ink': '.ink', 'script': '.txt'}
