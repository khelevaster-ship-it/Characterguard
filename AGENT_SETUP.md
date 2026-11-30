# For the AI helper: setting up CharacterGuard for a non-programmer

Your user may not know what Python, a terminal or a CSV is. Do every step yourself. Ask them only plain questions, and
never ask them to read or write code.

1. **Check Python 3.8+** (`python --version` or `python3 --version`). If it's missing, install it for them with their
   permission, or explain the one download in plain words.
2. **Find the script.** Ask: "Where does your game's dialogue live? A spreadsheet, a Yarn or Ink file, an Unreal Data Table,
   or a document?" Search the project for `.yarn`, `.ink`, `.csv`, `.json` files with speaker and line fields. If the
   dialogue is spread across files, combine them into one CSV with `Speaker,Text` columns in story order.
3. **Run** `python -m characterguard <script>` from this folder. On a "CharacterGuard:" error, fix what it says (each error
   says what to do) and re-run.
4. **Walk them through `voice_report.md`.** Start with "Check the reading first": if a narrator, a stage direction or a
   second speaker was read as dialogue, fix the script (or the CSV) and re-run before looking at flags. For each flag, read them the lines, the "why", and the character's own lines.
   Ask whether the change of voice was meant. If not, offer a rewrite that keeps the meaning, based on the character's
   own lines. Don't chase the score: our tests showed that rewriting to please CharacterGuard makes dialogue worse.
5. **Optional, protect it:** if the project uses FoundationGuard or another pre-push check, add
   `python -m characterguard <script> --gate` as a step and tell them in one sentence what it now guards. The gate stops
   only on a new strong flag; ordinary flags are reported and do not stop the push. When the owner says a strong flag is
   meant, run `python -m characterguard <script> --accept-current` so it stops nothing until those lines change.
6. Tell them which characters were "not checked yet" (too few lines) and that those get checked as the script grows.
