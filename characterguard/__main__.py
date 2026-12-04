"""CharacterGuard (for game developers).

  python -m characterguard MY_SCRIPT            check the script and write voice_report.md next to it
  python -m characterguard MY_SCRIPT --gate     same, but exit with an error on a NEW strong flag (for build checks);
                                                ordinary flags never stop the build, and neither do strong flags a
                                                writer has accepted; a script that can't be checked exits 2
  python -m characterguard MY_SCRIPT --accept-current
                                                after reviewing the report: accept today's strong flags (meant changes)
                                                into characterguard_accepted.txt beside the script
  python -m characterguard MY_SCRIPT --strict   flag more (catches more, more false alarms)
  python -m characterguard MY_SCRIPT --ai-habits
                                                also list characters who lean on an AI writing habit ("it's not X,
                                                it's Y"); a style note that never stops --gate. One text on its own:
                                                python -m characterguard.habits FILE

Scripts: CSV or JSON exports with Speaker and Text columns (Unreal Data Tables, spreadsheets), Yarn Spinner (.yarn),
Ink (.ink), or any text file with lines like 'ORLA: We cross at dawn.' AI-made (Claude), 2026."""
import argparse, json, sys
from pathlib import Path
from .readers import read_script, ScriptError, reading_notes
from . import drift, habits

def report_md(r, src, notes=()):
    out = [f"# CharacterGuard voice report for {src}", "",
           "Made by CharacterGuard (AI-made tool). A flag is a hint to re-read those lines, not a verdict: sometimes a "
           "character is meant to sound different (disguised, drunk, grieving). You decide.", ""]
    if notes:
        out += ["## Check the reading first", "CharacterGuard read the script as best it could. Please check these:"] + [f"- {x}" for x in notes] + [""]
    if 'problem' in r:
        out.append("**Can't check yet:** " + r['problem'] + "\n")
        if r['skipped']:
            out.append("## Not checked yet (too few lines to learn their voice)")
            out += [f"- {n.title()}: {w:,} words (needs at least {drift.MIN_VOICE + drift.BLOCK:,})" for n, w in r['skipped'].items()]
        return '\n'.join(out)
    total = sum(len(c['flagged']) for c in r['characters'].values())
    out.append(f"**{total} place(s) to look at** across {len(r['characters'])} characters "
               f"(about {r['block_words']} words checked at a time).\n")
    out.append("The counts under \"Why\" show where to look. Don't edit to these numbers: in our tests, rewriting lines to "
               "match the counts made the dialogue worse. Re-read the character's own lines instead.\n")
    for who, c in r['characters'].items():
        out.append(f"## {who} ({c['words']:,} words, {c['blocks_checked']} blocks checked)")
        if not c['flagged']:
            m = c.get('most_off')
            out.append("Sounds like themselves throughout." + (f" Closest call: {m['where']} ({m['how_far_off']}, flag line "
                       f"{r['threshold']}), worth a re-read if you changed it recently." if m and m['how_far_off'] > r['threshold'] / 2 else '') + "\n")
            continue
        for f in c['flagged']:
            out += [f"### {f['where']}", f"Starts: \"{f['first_line']}...\"",
                    (f"Closer to another character's voice than to their own: off by {f['how_far_off']} (flag line {r['threshold']}). Closest measured voice in this cast here: **{f['closest_voice']}** (a comparison, not a diagnosis)."
                     if f.get('kind') == 'closer to another character' else
                     f"Unlike their own other lines: {f['unlike_own_lines']} (flag line {r['self_threshold']}).") + (" **Strong flag.**" if f.get('strong') else "") + (" Accepted earlier as meant." if f.get('accepted') else ""),
                    "Why (counts in this block against what their other lines would lead you to expect):"] + [f"- {x}" for x in f['why'][:3]] + ["How they really sound (their own lines from elsewhere in the script):"] + [f"> {x}" for x in f['their_own_lines']] + [""]
    if r['skipped']:
        out.append("## Not checked yet (too few lines to learn their voice)")
        out += [f"- {n.title()}: {w:,} words (needs at least {drift.MIN_VOICE + drift.BLOCK:,})" for n, w in r['skipped'].items()]
    return '\n'.join(out)

def main(argv=None):
    ap = argparse.ArgumentParser(prog='characterguard', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('script'); ap.add_argument('--gate', action='store_true'); ap.add_argument('--strict', action='store_true')
    ap.add_argument('--speaker', help="name of the speaker column, if CharacterGuard can't find it")
    ap.add_argument('--text', help="name of the line column, if CharacterGuard can't find it")
    ap.add_argument('--out', help='where to write the report (default: voice_report.md next to the script)')
    ap.add_argument('--accept-current', action='store_true', help="accept today's strong flags as reviewed (meant changes)")
    ap.add_argument('--ai-habits', action='store_true', help='also list characters who lean on an AI writing habit (style note only)')
    ap.add_argument('--accepted', help='the accepted-flags file (default: characterguard_accepted.txt next to the script)')
    a = ap.parse_args(argv)
    try: rows = read_script(a.script, a.speaker, a.text)
    except ScriptError as e: print(f"CharacterGuard: {e}", file=sys.stderr); return 2
    src = Path(a.script); acc_path = Path(a.accepted) if a.accepted else src.with_name('characterguard_accepted.txt')
    accepted = {l.split()[0] for l in acc_path.read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')} if acc_path.exists() else set()
    r = drift.analyse(rows, threshold=drift.THRESHOLD * (0.6 if a.strict else 1), self_threshold=drift.SELF * (0.75 if a.strict else 1))
    for c in r.get('characters', {}).values():
        for f in c['flagged']: f['accepted'] = f['id'] in accepted
    out = Path(a.out) if a.out else src.with_name('voice_report.md')
    notes = reading_notes(rows)
    md = report_md(r, src.name, notes)
    if a.ai_habits:
        r['ai_habits'] = habits.by_character(rows)
        md += '\n\n' + habits.report_md(r['ai_habits'])
    out.write_text(md, encoding='utf-8')
    out.with_name(out.stem + '.voice.json').write_text(json.dumps(r, indent=1), encoding='utf-8')
    n = sum(len(c['flagged']) for c in r.get('characters', {}).values())
    print(f"CharacterGuard: {'cannot check yet: ' + r['problem'] if 'problem' in r else str(n) + ' place(s) to look at'}. Report: {out}")
    strong = [(who, f) for who, c in r.get('characters', {}).items() for f in c['flagged'] if f.get('strong')]
    new = [(who, f) for who, f in strong if not f['accepted']]
    if notes: print(f"CharacterGuard: {len(notes)} note(s) on how the script was read; see the top of the report.")
    if a.accept_current and new:
        with acc_path.open('a', encoding='utf-8') as fh:
            if not accepted: fh.write("# Strong flags a writer reviewed and kept on purpose. One per line: id, who, where.\n")
            for who, f in new: fh.write(f"{f['id']} {who} {f['where']}\n")
        print(f"CharacterGuard: accepted {len(new)} strong flag(s) into {acc_path}. They stay accepted until those lines change.")
        new = []
    if a.gate and 'problem' in r: print("CharacterGuard: the script could not be checked; stopping the build."); return 2
    if a.gate and new: print(f"CharacterGuard: {len(new)} new strong flag(s); stopping the build. If they are meant, "
                             f"run again with --accept-current."); return 1
    return 0

if __name__ == '__main__': sys.exit(main())
