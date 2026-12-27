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

## What this is for

CharacterGuard is meant to become **a general-purpose generative narrative engine**: a tool that, while a game is being played, can create characters,
relationships, dialogue, storylines that connect, quest chains, and play that has consequences.

**How we will know it worked:** the system creates a compelling, coherent, playable experience that nobody on the development team wrote or saw coming.
Before the final test the team seals a list of the stories it expects. People then play, and say what they remember and what they would go back for. A
story counts only if it is on no sealed list, no person wrote it, and its record shows step by step how it came about.

We are far from that. What exists today is a checker, a writing kit and some failed trials. Everything below is a step towards it, and says so.

**Rules for every step**

- **The world has the last word.** Anything may suggest a new intention, circumstance, agreement, conflict or mix of things the world can already do.
  Only the game's own simulation decides whether it is valid and what comes of it.
- **Characters choose for themselves.** A story can ask someone to do something. It can never make them do it.
- **What happened stays happened.** The record is added to, never rewritten.
- **Same seed and same inputs, same story,** on every machine, so replays and multiplayer keep working.
- **Each step is useful alone, measured, and can be taken out again.** With it switched off the world is exactly what it was.
- **No two characters in one game share a voice.** A character's secrets never reach the part that writes lines, so it cannot leak them. Every line is
  checked before it is shown, with a plain line or silence if a check fails.
- **Public-domain text only** for training or examples, unless a licence plainly allows it. AI-written work is always disclosed. **No tuning against AI-text detectors.**

The first proving ground is a small text-based roguelike. Nothing here goes into a larger game until it has earned its place there.

There are two halves: **the story engine** (what happens, and why it matters) and **the voices** (how people say it).

## The story engine

The choices that could box this in for good, and what we chose, are in [docs/STORY_ENGINE_DECISIONS.md](docs/STORY_ENGINE_DECISIONS.md). A new choice of
that kind goes on that list before it is made.

| Step | What it adds | Useful alone because | Measured by | Status |
|---|---|---|---|---|
| E1 Story ledger | A record of what happened, who saw it, who heard it and what caused it. No AI. | Any game can ask "who knows this, and how?" | Nobody ever knows something they could not have learned; same seed, same record | Done: 7 of 7 marks passed on 1,000 test worlds ([results](evidence/RESULTS_story_ledger.md)) |
| E2 Agreements and wants | People make and keep, or break, agreements that last until something the world can check. First kind: sharing food. They also go after things that last: get someone fed, win back trust, make someone answer for it, pay someone back. No AI. | It changes who eats, and what people hold against each other | The same worlds run with and without it, and a separate checker finds no want without a real reason | In a test world. Sharing food: 4 of 7 marks passed ([results](evidence/RESULTS_story_ledger.md)). Wants about food: 8 of 10 marks passed ([results](evidence/RESULTS_wants.md)). Love, leaving, knowing a craft and sickness: 10 of 11 ([results](evidence/RESULTS_lives.md)) |
| E3 Storylines | Notices when events have become a story worth following, and keeps track of it | A game can say "this is worth going back to" | People who weren't told which is which pick the noticed ones over random ones | Proposed |
| E4 Quest chains | Things a player can do about a storyline, with more than one way through | Tasks that come from real trouble | A robot player finishes them, or fails for a reason it can name | Proposed |
| E5 Scenes and lines | Hands the voices a short record of what must be said, and by whom | Lines that match what happened | Blind comparison with plain fallback lines | Proposed |
| E6 A generator that proposes | An AI model suggests new intentions, circumstances, agreements and conflicts. The world accepts, refuses or lets them fail | Stories the rules alone would never reach | Share of proposals the world accepts, and whether readers can tell its worlds are richer | Proposed |
| E7 The whole thing, played | People play it for an evening | It is the point | The measure at the top of this page | Proposed |

E1 and E2 are built so that E6 needs no rebuild. The plain rule in E2 already hands in its agreements through the same door a model would use later, and gets the same yes or no.

## The voices

### Stage 1: a local language model that writes the lines (planned)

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

### Stage 2: better voice cards without any training (in progress)

Cheap fixes first, in case no training is needed:

- Code decides how often a habit (such as an oath) appears, instead of asking the model to ration it.
- Each character copies the real lines of **one** donor character from a public-domain play, chosen for how distinct they sound.
- Of several tries, show the one least like what the other characters just said.

First trial: it fell short of its pass line, though tics and wrong meanings fell. We are working out whether a short
line leaves enough room for any voice after its required facts. A large-model run on the same casts shows the best we can hope for.

### Stage 3: our own literary model (planned, trial first)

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

### Stage 4: connecting to a sandbox game (planned)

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
