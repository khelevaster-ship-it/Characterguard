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

