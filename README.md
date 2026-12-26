<p align="center"><img src="docs/img/hero.svg" width="800" alt="CharacterGuard. Find the lines where a character stops sounding like themselves."></p>

<p align="center">A voice checker for game writers and the AI helpers they write with.<br>Point it at your script and it shows where a character's lines drift into someone else's voice, and why.</p>

<p align="center"><img src="https://img.shields.io/badge/version-0.4.0--dev-b392f0" alt="Version 0.4.0 in development"> <img src="https://img.shields.io/badge/tests-83%20passing-b392f0" alt="83 tests passing"> <img src="https://img.shields.io/badge/python-3.8%2B-3776ab" alt="Python 3.8 or newer"> <img src="https://img.shields.io/badge/outside%20code-none-8b949e" alt="No outside code"> <img src="https://img.shields.io/badge/internet-not%20needed-8b949e" alt="No internet needed"> <img src="https://img.shields.io/badge/licence-MIT-8b949e" alt="MIT licence"></p>

<p align="center"><a href="#start-in-one-line">Start</a> · <a href="#what-it-finds">What it finds</a> · <a href="#proof">Proof</a> · <a href="#limits">Limits</a> · <a href="docs/GUIDE.md">Guide</a> · <a href="ROADMAP.md">Roadmap</a></p>

> [!NOTE]
> **Beta, and AI-made.** Claude (Anthropic) wrote the code and the tests and judged the results. No person has judged
> its flags yet. A flag is a hint to re-read, not a verdict: characters are sometimes meant to sound different (in
> disguise, drunk, grieving). You decide.

## See it catch something

<p align="center"><img src="docs/img/caught.svg" width="680" alt="A real report on the bundled example: lines secretly moved from Surface to Sir Peter are flagged, CharacterGuard names Surface as the closest voice, lists three habits that differ and quotes Sir Peter's own lines."></p>

<p align="center"><sub>From the bundled example, Sheridan's <i>The School for Scandal</i>. A block of Surface's lines was moved under Sir Peter's name on purpose.<br>CharacterGuard flags it and names Surface. The words are the report's own; the picture is trimmed to fit.</sub></p>

## What it finds

It learns each character from their own lines in your script, then reads the script about 250 words at a time and
flags two kinds of place:

- **Closer to another character:** the lines sound more like someone else in the cast.
- **Unlike their own other lines:** a narrator's voice, or a strong modern voice, slipping in.

For each flag it names the closest voice in the cast, shows which habits differ (as plain counts), and quotes a few of
the character's most typical lines to re-read before you fix it.

**Optional, AI habits** (`--ai-habits`): also lists characters who lean on "it's not X, it's Y" and similar
constructions that writing AIs overuse. A style note only; see [docs/GUIDE.md](docs/GUIDE.md).

**It reads** spreadsheets and CSV, Unreal Engine Data Tables, Yarn Spinner, Ink, and plain `NAME: line` scripts.
Details: [docs/GUIDE.md](docs/GUIDE.md).

## New, in progress: write a whole story with your AI helper

**Beta.** Give this folder to your AI helper and say: *"Write my story by following AGENT_WRITE.md."* It asks you plain
questions, plans the story for your approval, gives each main character a voice you pick from auditions, and writes scene
by scene against a craft card, a story record and a critic's notes. Your helper runs the checks
(`python -m characterguard.kit check STORY_FOLDER 012` and friends); you never have to.

| Check | Tested how | Result |
|---|---|---|
| Story record: speaker not there, dead, journey too fast, wrong holder, fact changed, untold fact, pay-off without set-up | 40 planted in a test story | 40 caught, 0 false alarms |
| End of story: set-ups never paid, objects never used, characters who vanished | 10 pay-offs removed | 10 listed |
| Over-used AI words (word lists from slop-guard, credited) | rate in human writing | all 5 groups under 1 per 1,000 words |
| Voice check against a character's kept lines; sound-alike pairs | old plays | **failed**, so off by default |

Nothing yet shows that a story written with the kit reads better than one your helper writes alone; that needs a full
story run and human readers (evidence/RESULTS_v0.4.md).

## Start in one line

Install Python 3.8 or newer ([python.org](https://www.python.org/downloads/)), download this repository (green
**Code** button, then **Download ZIP**) and unzip it. Then, in a terminal in that folder:

    python -m characterguard path/to/your_script.csv

It writes `voice_report.md` next to your script, in plain words, one section per character. Try it first on the
example: `python -m characterguard examples/school_for_scandal.csv`

**Don't code?** Give this folder to your AI helper (Claude Code, Cursor, Copilot and so on) and say:
*"Set up CharacterGuard on my script by following AGENT_SETUP.md."*

**Guard your pushes:** `--gate` stops on a new strong flag and works as a [FoundationGuard](https://github.com/khelevaster-ship-it/Foundation_Guard)
gate step. See [docs/GUIDE.md](docs/GUIDE.md) for this and the other options.

## Proof

Every test uses public-domain plays from Project Gutenberg that CharacterGuard had never seen. Pass lines were
written before each run, and failures are kept. The results are AI-made and judged by their author; each claim and
its file are listed in [evidence/EVIDENCE.md](evidence/EVIDENCE.md).

| Test | Result |
|---|---|
| Name the right speaker from 1,000 words (7 plays) | **78.9%**; standard SVM 71.7%, sentence-embedding model 76.0% |
| Same from 250 words | 60.0%, a **tie** with SVM (59.2%) and mpnet (62.4%) |
| Another character's lines planted under a name (4 held-out plays) | **93.8%** caught, 6.3% false alarms per block |
| Same, in a cast of only two | **84.2%** caught, 6.1% false alarms |
| Lines from a different play planted, one block | **51.5%** caught, 2.1% false alarms |
| That drift running for three blocks in a row | **26.6%** flagged: **fails** our 50% line |
| AI habits: antithesis flag, recent chat-model texts (10,775 texts) | **15.6%** flagged, people 5.5%: **fails** our 20% line |
| AI habits: even sentence lengths, same texts | **33.4%** flagged, people 5.1% |
| AI habits: tease-then-reveal ("The real difference is trust."), same texts | **0.4%** flagged, people 2.3%: **fails**, so a note to the writer only |

**Fixing lines with its help** (AI readers only): rewriting to please the score made lines worse. Its notes helped a
writer who did not have the character's lines, but lost to a writer who simply had them. So give your writer, human or
AI, the character's own lines first; the report quotes some. More: [docs/FIX_LOOP_PROCEDURE.md](docs/FIX_LOOP_PROCEDURE.md).

## What it is not

- Not a judge of personality or plot. It measures word and punctuation habits, so a character can say something out
  of character in a perfectly matching style and it won't notice.
- Not a score to write to. Don't edit lines to match the counts.
- Not an AI-text detector, and not for identifying real people's writing. The optional AI habits check included:
  people use those habits too, and it is not tested against any detector.

## Limits

- English only. Tested on public-domain plays, not game scripts.
- Drift that runs on for many lines is mostly missed, and so is drift that flattens a voice (dashes, exclamations and
  oaths taken out). Writing AIs often drift this way.
- Each character needs about 1,250 words of lines before they can be checked; smaller parts are listed as
  "not checked yet". Scenes under about 250 words can't be judged reliably.
- Scores are set across the whole script, so one character's flags can change when another's lines change.
- The bundled example also has one known false alarm (Charles, rows 363 to 447, an in-character scene).

<details>
<summary>How it works, and credits</summary>

- Method: Cosine Delta (Smith and Aldridge 2011) on word habits and 4-letter patterns, measured against a scale built
  from dialogue by 694 authors of public-domain novels on Project Gutenberg. Only word counts ship, no text. The full
  list of books is in [CREDITS.md](CREDITS.md).
- Example and test plays from Project Gutenberg (public domain in the US). Rival methods in the tests used
  scikit-learn (BSD-3) and sentence-transformers models (Apache-2.0); neither is needed to run CharacterGuard.
- Thanks to Project Gutenberg's volunteers.

</details>

## Roadmap

CharacterGuard is meant to grow into a general-purpose generative narrative engine: characters, relationships, dialogue, storylines and quest chains created while a game is played, with the game's own world always having the last word. The steps, what each has shown so far, and how we will judge the end are in [ROADMAP.md](ROADMAP.md). They are plans, not promises.

## Licence

MIT. Free to use, change and share. See [LICENSE](LICENSE).
