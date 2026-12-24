# Roadmap

Where CharacterGuard may go next. **Nothing here is promised.** Each stage is marked **done**, **in progress**,
**planned** (we intend to try it) or **proposed** (an idea we have not decided on). Every stage has to pass tests
whose pass lines are written before the run, and failures are kept (see [evidence/](evidence/EVIDENCE.md)).

## Where it is now

- **Done:** the voice-drift checker (v0.2), the AI-habits check and the story-writing kit (v0.3 and v0.4, beta).
  The record checks and end-of-story pass work on a test story.
- **Tried and failed, so off by default:** the voice check against a kept bank of lines, casting distance, and the
  sound-alike check. They missed their pass lines (details in [evidence/RESULTS_v0.4.md](evidence/RESULTS_v0.4.md)).
  Short samples are the main problem.
- **Not shown yet:** that a story written with the kit reads better to people than one an AI writes alone.

## The goal behind the next stages

Generated lines for characters in sandbox games (worlds where nobody scripted every line) that sound good and
distinct. The rules we are holding ourselves to:

- **No two characters in one game share a voice.**
- **Lines are presentation only.** The game's simulation decides what is said; the wording layer decides only how.
  This keeps a game reproducible (same world, same events).
- **A character's secrets never reach the wording layer,** so it cannot leak them.
- **Every line is checked** before it is shown, with a plain fallback line (or silence) if a check fails.
- **Public-domain text only** for training or examples, and AI-written work is always disclosed.
- **No tuning against AI-text detectors.**

## Stage 1: a local language model that writes the lines (planned)

A small model running on the player's own computer, with no internet, writes each line from a short record (who
speaks, to whom, what must be said, what may be mentioned, the mood) and the speaker's voice card.

- **Voice cards:** each character gets a mix of about 14 "dials" (sentence length, oaths, humour, where their images
  come from, pet words and so on), built from their traits and the world's seed, with code making sure no two match.
- **Candidate base model:** a Gemma 4 model in its small sizes, which did best of those we measured. Its licence,
  speed and memory use are checked before we commit. (**Proposed** until those checks pass.)
- **Sandbox games first:** a text-based generative roguelike, then a larger world-simulation game.
- **First measurements,** planned before any line ships: how fast it runs on ordinary player hardware, and whether
  readers can tell voices apart in lines of about ten words.

What we know so far: the best small model passed about 91% of our automatic checks, but that figure is too kind. A
careful read found refusals that agreed, and lines leaning on one habit ("tics"). Lines built from scraps of many old-novel
characters came out flat.

## Stage 2: better voice cards without any training (in progress)

Cheap fixes first, in case no training is needed:

- Code decides how often a habit (such as an oath) appears, instead of asking the model to ration it.
- Each character copies the real lines of **one** donor character from a public-domain play, chosen for how distinct they sound.
- Of several tries, show the one least like what the other characters just said.

First trial: it fell short of its pass line, though tics and wrong meanings fell. We are working out whether a short
line leaves enough room for any voice after its required facts. A large-model run on the same casts shows the best we can hope for.

## Stage 3: our own literary model (planned, trial first)

A fine-tune of the base model, not a model built from scratch.

- **Idea:** train on real dialogue by named speakers from public-domain books and plays. Each training example is a
  short record plus six of the speaker's real lines, and the target is the speaker's real line. At play time each
  character is given one donor, chosen by seed and not reused in a game.
- **Every line it learns from is written by a person.** Only the records are machine-made, and code checks that the
  required facts appear word for word.
- **Rented GPU time, not bought hardware,** with a small trial before a full run. The trial must beat the current setup on a sealed test set.
- **Book rules:** only books whose authors and translators died in 1925 or earlier and that were first published
  before 1931; Project Gutenberg's header and name stripped; a filter for slurs, dialect spelling and archaic speech.
- **A meaning check (proposed):** a pass that catches a line saying something the record does not allow. We would test it on planted slips.
- **Training from scratch (proposed, optional):** only after the fine-tune, as a capped comparison.
  Our books support only a very small model, and we think it is unlikely to win.

## Stage 4: connecting to a sandbox game (planned)

A small plain C++ core beside the game's simulation, fixed records in and a fingerprint of the chosen lines out, so a
port can be proven identical. Same seed and utterance number give the same line on every machine, or lines are logged as text if the model cannot promise that.

- The roguelike is the first testbed: marks on lines can be reproduced from the seed.
- A larger world-simulation game follows.
- **Open question:** a local model cannot promise identical text on different hardware.

## Later ideas (proposed)

- Stage 1's checks gate the story-writing kit, so a story-writing AI uses the same voice cards.
- Tools for non-coders: a one-line install and clearer reports.
- Human readers: blind reads of voices, and a full story run, the evidence the kit still lacks.

## How we change this file

Stages move from proposed to planned to in progress to done only with a test result behind them, and a stage that fails its pass lines is marked failed here and in `evidence/`.
