"""CharacterGuard story-writing kit (v0.4).

  python -m characterguard.kit new STORY_FOLDER ["Working title"]   make a story folder (see AGENT_WRITE.md)
  python -m characterguard.kit grid STORY_FOLDER                    the cast grid: open combinations, pairs too alike
  python -m characterguard.kit audition STORY_FOLDER NAME           check NAME's auditions before your user picks
  python -m characterguard.kit brief STORY_FOLDER NNN               check scene NNN's brief against the record
  python -m characterguard.kit check STORY_FOLDER NNN               every check that is on, for scene NNN
  python -m characterguard.kit critic STORY_FOLDER NNN              check the form of the critic's notes and the revise log
  python -m characterguard.kit ten STORY_FOLDER                     the every-ten-scenes list
  python -m characterguard.kit report STORY_FOLDER                  the end-of-story report (writes story_report.md)
  python -m characterguard.kit export STORY_FOLDER FORMAT           csv, unreal, yarn, ink or script

The kit is a set of files the AI helper follows (a writing guide, a craft card, a critic checklist, casting steps and
templates) plus these checks, each behind its own line in the story's settings.txt. They print notes, never a score.
Exit codes: 0 nothing must be fixed, 1 something must be fixed, 2 the command couldn't run. AI-made (Claude), 2026."""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, 'kit_files')
STORY = os.path.join(FILES, 'story')
GUIDES = ('CRAFT.md', 'CRITIC.md', 'AUDITIONS.md', 'YARDSTICK.md')

def new(folder, title='Untitled story'):
    """Copy the story templates into `folder` (which must be new or empty) and put the title in the bible.
    Returns the list of files made, relative to the folder."""
    if os.path.exists(folder) and (not os.path.isdir(folder) or os.listdir(folder)):
        raise FileExistsError(f"{folder} already exists and is not empty; pick a new folder so nothing is overwritten.")
    shutil.copytree(STORY, folder, dirs_exist_ok=True)
    bible = os.path.join(folder, 'bible.md')
    with open(bible, encoding='utf-8') as f: text = f.read()
    with open(bible, 'w', encoding='utf-8') as f: f.write(text.replace('# TITLE', '# ' + title.strip(), 1))
    made = []
    for root, _, names in os.walk(folder):
        made += [os.path.relpath(os.path.join(root, n), folder).replace(os.sep, '/') for n in names]
    return sorted(made)

def _say(title, items, empty="Nothing."):
    print(title)
    for x in items or [empty]: print("  - " + x)

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] not in COMMANDS or len(argv) < 2:
        print(__doc__); return 2
    cmd, folder = argv[0], argv[1]
    if cmd == 'new':
        title = ' '.join(argv[2:]) or 'Untitled story'
        try: made = new(folder, title)
        except FileExistsError as e: print(f"CharacterGuard: {e}", file=sys.stderr); return 2
        print(f"CharacterGuard: story folder ready at {folder} ({len(made)} files). Next: follow AGENT_WRITE.md, step 1.")
        print(f"  Guides to read: " + ', '.join(os.path.join(FILES, g) for g in ('CRAFT.md', 'AUDITIONS.md', 'YARDSTICK.md')))
        return 0
    from .story import Story
    from . import record, casting, storykit, phrases
    try: st = Story(folder)
    except FileNotFoundError as e: print(f"CharacterGuard: {e}", file=sys.stderr); return 2
    arg = argv[2] if len(argv) > 2 else None
    if cmd in ('audition', 'brief', 'check', 'critic', 'export') and not arg:
        print(f"CharacterGuard: '{cmd}' needs one more word (see below).\n" + __doc__, file=sys.stderr); return 2
    if cmd == 'grid':
        g = casting.grid_report(st)
        _say("Pairs who share scenes but differ on fewer than three columns:", [f"{a} and {b} ({d} columns differ)" for a, b, d in g['close_pairs']])
        _say("Open combinations (manner and talk):", g['open'], "None: every combination is taken.")
        _say("Words the grid doesn't use:", [f"{n}, {c}: '{v}'" for n, c, v in g['bad_values']])
        _say("Cast with a card but no grid row:", g['missing'])
        _say("Names that look alike:", [f"{a} and {b}" for a, b in casting.name_lookalikes(st.cards)])
        return 1 if g['close_pairs'] or g['bad_values'] else 0
    if cmd == 'audition':
        rs = casting.audition_report(st, arg)
        if not rs: print(f"CharacterGuard: no auditions found at cast/auditions/{arg.upper()}.A.txt and so on.", file=sys.stderr); return 2
        for r in rs:
            print(f"Audition {r['audition']} ({r['words']} words)")
            notes = [f"Never word: {w}" for w in r['never']] + [f"AI habit: \"{h['sentence']}\"" for h in r['habits']] + \
                    [f"Repeated in most scenes (a tic?): \"{t}\"" for t in r['tics'][:3]] + \
                    [f"Very close to {o}'s voice: read them side by side" for o in r['too_close']] + \
                    [f"Far from every voice in the cast: check it belongs in this story" for _ in r['too_far'][:1]]
            for n in notes or ["Nothing to note."]: print("  - " + n)
            if r['nearest']: print(f"  Nearest existing voice: {r['nearest']}")
        print("Closeness is a hint only: the casting distance test reached 70.7% where 75% was needed (evidence/RESULTS_v0.4.md).")
        return 0
    if cmd == 'brief':
        probs, slice_ = record.check_brief(st, arg.zfill(3))
        _say(f"Brief {arg} against the record:", [("MUST FIX: " if p['must'] else "") + p['text'] for p in probs], "No conflicts found.")
        _say("Record lines that touch this scene (read these, not the whole record):", slice_, "None.")
        return 1 if any(p['must'] for p in probs) else 0
    if cmd == 'check':
        r = storykit.check_scene(st, arg.zfill(3))
        _say(f"Scene {arg}: must fix", r['must']); _say("May fix (only with a reason)", r['may']); _say("Notes", r['info'])
        return 1 if r['must'] else 0
    if cmd == 'critic':
        sc = arg.zfill(3)
        probs = storykit.check_critic(st, sc) + storykit.check_log(st, sc)
        _say(f"Critic notes and revise log for scene {sc}:", probs, "In order.")
        return 1 if probs else 0
    if cmd == 'ten':
        t = record.ten_list(st)
        _say(f"Set-ups due within ten scenes of {t['now']} (or overdue):", [f"{s}: {x} (due {d})" + (" OVERDUE" if o else "") for s, x, d, m, o in t['due']])
        _say("Main characters not seen for ten scenes or more:", [f"{n} (last seen {s or 'never'})" for n, s in t['unseen']])
        if st.on('echo_check'):
            _say("Phrases several characters share (one of them probably shouldn't):", [f"\"{e['phrase']}\": {', '.join(e['who'])}" for e in phrases.echoes(st)[:10]])
        if st.on('sound_alike'):
            _say("Pairs whose recent lines sound alike (note only; this check failed its test):", [f"{x['a']} and {x['b']}" for x in casting.sound_alike(st)])
        return 0
    if cmd == 'report':
        text = storykit.report(st)
        with open(os.path.join(folder, 'story_report.md'), 'w', encoding='utf-8') as f: f.write(text)
        print(text); print(f"(written to {os.path.join(folder, 'story_report.md')})")
        return 0
    if cmd == 'export':
        if arg not in storykit.FORMATS:
            print(f"CharacterGuard: unknown format '{arg}'. Use one of: {', '.join(storykit.FORMATS)}.", file=sys.stderr); return 2
        out = os.path.join(folder, 'export', 'story' + storykit.EXT[arg])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8', newline='') as f: f.write(storykit.export(st, arg))
        print(f"CharacterGuard: {len(storykit.story_rows(st))} lines written to {out}."); return 0
    return 2

COMMANDS = ('new', 'grid', 'audition', 'brief', 'check', 'critic', 'ten', 'report', 'export')

if __name__ == '__main__': sys.exit(main())
