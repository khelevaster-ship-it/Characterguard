# CharacterGuard guide

The front page is [README.md](../README.md). This page has the detail.

## What it reads
- **Spreadsheets / CSV / TSV** with a speaker column and a line column (it recognises Speaker, Character, Name, Text, Line,
  Dialogue, SourceString and similar; or name them with `--speaker` and `--text`).
- **Unreal Engine Data Tables** exported as CSV or JSON.
- **Yarn Spinner** (`.yarn`) and **Ink** (`.ink`): `Name: line` style, including Ink choices (`* [Yes] JOE: Fine.`).
  Markup, tags and commands are taken out and listed in "Check the reading first".
- **Plain scripts**: `ORLA: We cross at dawn.`, `ORLA (whispering): Quiet now.`, or screenplay style (NAME on its own
  line, the speech below).
- A speech longer than about 250 words is split at sentence ends, so one long speech does not become one oversized block.
All five formats of the included example read the same dialogue (checked automatically); the place labels differ by
format ("row 363" in a CSV, "line 364" in a text file).

## Options
- `--gate` returns an error on a **new strong** flag, and exit code 2 if the script could not be checked at all. Ordinary
  flags never stop it. Expect it to stop about half of clean scripts the first time (it stopped 2 of 4 clean held-out
  plays, and it stops on the bundled example, an in-character scene: Charles, rows 363-447). It works as a FoundationGuard
  gate step.
- `--accept-current`: after you have read the report, accept today's strong flags as meant. They are written to
  `characterguard_accepted.txt` beside the script and no longer stop `--gate` until those lines change.
- `--strict` flags more, catching more drift at the cost of more false alarms.
- `--out FILE` writes the report somewhere else (a `NAME.voice.json` copy is written beside it for tools).
- `--ai-habits` (off unless asked) adds a section listing characters whose lines lean on antithesis, a habit writing AIs
  overuse ("it's not X, it's Y", "doesn't X, it just Y", "not only X but Y"), with up to three of their sentences. It is a
  style note: it never changes the voice flags or stops `--gate`. When most of a cast shares the habit, the report says it
  is probably the writer's (or the writing AI's), not the characters'.
  It also notes the tease-then-reveal line ("What really gave them away was rhythm.", "The real difference is trust.",
  "The catch? It costs money.") when at least half the cast does it; one character who talks that way is left alone. This
  one missed its pass line (people use it more than models in our test texts), so it is a note only and never counts
  toward an AI-habits flag. [evidence/RESULTS_v0.5_reveal.md](../evidence/RESULTS_v0.5_reveal.md).

## One text on its own (AI habits)
`python -m characterguard.habits FILE` (or `-` to paste text) checks a single text, such as a draft post or a page of
generated lore, for antithesis and for unusually even sentence and paragraph lengths, and quotes any tease-then-reveal line
with "Say the point first" (a note only). It exits 1 when one of them passes
its flag line. For lines generated live, `habits.unlike_own(new_line, the_characters_own_lines)` says whether a new line
uses antithesis when the character's own lines rarely do. Figures and limits: [evidence/RESULTS_v0.3.md](../evidence/RESULTS_v0.3.md).
Antithesis alone flags only about 1 in 6 texts from recent chat models (and 1 in 18 human texts), so read the sentences
it lists rather than trusting the yes/no. Evenness separates better but also flags formal prose (abstracts, essays).


## The story-writing kit (v0.4 beta)
The AI helper follows `AGENT_WRITE.md` and runs these; each prints notes, never a score. Exit 1 means something must be
fixed, 2 that the command couldn't run.

| Command | When | What it does |
|---|---|---|
| `python -m characterguard.kit new STORY_FOLDER` | once | makes the story folder |
| `... kit grid STORY_FOLDER` | casting | open grid combinations, pairs who share scenes but differ on fewer than three columns, look-alike names |
| `... kit audition STORY_FOLDER NAME` | casting | Never words, AI habits, tics and closeness (a hint only) for each audition |
| `... kit brief STORY_FOLDER NNN` | before a scene | the brief against the record, and the record lines worth reading |
| `... kit check STORY_FOLDER NNN` | after a scene | every check switched on in settings.txt |
| `... kit critic STORY_FOLDER NNN` | after the critic | the critic's notes are in form (every question, at most five quotes, quotes real, no score, no rewording) and there was one revise round |
| `... kit ten STORY_FOLDER` | every ten scenes | set-ups due, characters unseen, shared phrases, sound-alike pairs (if on) |
| `... kit report STORY_FOLDER` | at the end | story_report.md: unpaid set-ups, unused objects, vanished characters, timings, open questions, what wasn't checked |
| `... kit export STORY_FOLDER FORMAT` | at the end | csv, unreal, yarn, ink or script, into STORY_FOLDER/export/ |

The record format is at the top of `record.txt` in a new story folder. A worked example of a small story with its record,
briefs and cards is in `tests/fixtures/story_mill/`.
