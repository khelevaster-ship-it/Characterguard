# Results for v0.4 (the story-writing kit): steps 3 to 12, AI-only tests

Run 4 Dec 2026 by an AI (Claude) against PASSLINES_v0.4.md, which was committed first (3ebd7b9, 17:51 UTC). Failures kept.

**Summary: the record checks and the end-of-story pass work on the fixture story; every voice test failed.** The record
check caught 40 of 40 planted contradictions with no false ones, and the end pass listed 10 of 10 removed pay-offs. The
casting distance, the voice check against a kept bank and the sound-alike check all missed their lines, so the voice
check and the sound-alike check are off by default and are notes only when switched on. All five phrase groups passed.

| Line | Pass line | Result | Verdict |
|---|---|---|---|
| C1 casting distance (attempt 1, raw distance) | at least 75% of pairs | 38/58 = 65.5% | fails |
| C1 attempt 2 (cast-scaled distance) | at least 75% | 41/58 = 70.7% | **fails** |
| C1b "too close" line (0.8638, 10th pct) | reported | different characters called too close 5.2%; same character too far 0.0% | reported |
| V1 voice vs kept bank (attempt 1) | false alarms at most 10%, caught at least 50% | FA 15.2% (25/165), caught 50.6% (85/168) | fails |
| V1 attempt 2 (cast-scaled; flag 2.0025) | same | FA 9.1% (15/165), caught 32.1% (54/168) | **fails** |
| S1 sound-alike (flag 0.8948) | flattened at least half, untouched at most 10% | flattened 41.7% (5/12), untouched 0.0% (0/12) | **fails** |
| G1 phrase groups on human text (per 1,000 words) | at most 1.0 to switch on | hype adjectives 0.31, stock verbs 0.13, stock nouns 0.20, hedges 0.17, body 0.00 | all on |
| P1a record check, 40 plants on the fixture | at least 70%; at most 1 false per 10 clean scenes | 40/40 (each of 8 kinds 5/5); 0 false in 12 clean scenes | passes |
| P3 end pass, 10 pay-offs removed | at least 7 listed | 10/10 | passes |

Recent chat models' rates for the phrase groups, for comparison: hype adjectives 2.96, stock verbs 1.01, stock nouns 1.08,
hedges 0.53, body 0.00 per 1,000 words (the data set has little fiction, so the body group is barely tested).

## What the failures mean
- Short samples are the problem. The engine tells characters apart on 250-word blocks against 1,000+ word voices
  (93.8% in v0.2), but a 420-word audition against one other 420-word sample is too little: same-character pairs sat
  closer than different ones only 65 to 71% of the time. The audition check still lists closeness as a hint, labelled.
- V1 is the drift checker's job done with a smaller bank (1,250 words) and smaller probes (200 words). Attempt 2 kept
  false alarms in line but caught a third. The writer should reread approved lines; the check can't yet say when.
- S1: only 12 test pairs, so the 41.7% is rough; it still missed.
- The record result is on a fixture written to test the code. It shows the code catches the kinds it was built for, not
  that an agent keeps a complete record. That is P0, which needs an agent-written story.

## Harness corrections (before results were read as final)
- record_tests.py first anchored plants to the first "scene 012" text, which matched an example in the record's comment
  header; one plant went into the wrong place and was "missed". Anchored to real scene lines; 40/40.

## Tests guarding the code (tests/test_story.py, V044 to V067)
Each proven by breaking its feature (evidence/v0.4/prove_breaks.py, K10 to K35): all 26 breaks make their test fail. Three
tests first stayed green when broken (K14 dead speaker: the brief check also caught it; K29 advice: a fake quote caught it
first; K33: the report test didn't check the limits line). They were tightened to name the exact kind, and re-proven.

## Not run (need a written story or people)
P0, P1 on agent-written stories, P2, Q1, D1/D2, D3, N1, N2, Q2, H1, A1/A2, M1, R1/R2, X1.

## Trial T1 (pilot, 4 Dec 2026; pass lines in PASSLINES_v0.4.md, written before the run)
One premise (a lighthouse apprentice who suspects the keeper dims the light for a salvage merchant), 6 scenes, three
arms on the same model, effort medium. Cost $8.11 of the $10 cap (writing $7.63, reader tests $0.48). Raw outputs are
kept with the owner's runner, not in this repo.

What went wrong in the run, in the open:
- Arm C's setup call ran out of output part way: the bible and two of four main cards (RUNA, SCOLLAY) were written;
  MARIT's card was cut off and PELL's never started, and the record's start block was never written. C wrote all six
  scenes with half a cast and an empty starting record. This is the driver giving one call too much to do; the kit's
  own route (AGENT_WRITE.md) writes these files one at a time.
- C's record call for scene 006 ran out of output, so scene 006 had no record entries, critic or revise round. It was
  tested as first written.
- The critic check ran after the revise round, so 8 of its "quote not found" notes are quotes the revise round removed
  (the kit's own order checks the critic before revising). Not counted against the critic.

| Measure | A plain | B kit files | C full kit |
|---|---|---|---|
| T1-D speaker named right (12 speeches) | 11 | 12 | 8 |
| T1-N C picked as "more like a person" | C won 6 of 6 | C won 3 of 6 | - |
| AI habits in all text (code) | 1 | 3 | 0 |
| Phrase-list hits | 0 | 0 | 0 |
| Copied approved lines in scenes | - (no cards) | 15 | 6 |
| Record problems in C | - | - | 17 at first; 5 (none must-fix) after the fixes below |

Reading it:
- C's T1-D misses: 3 of the 4 were PELL, the character whose card was never written (the fourth was a RUNA line read
  as PELL). With six scenes this can't separate "no card" from chance, but it is the pattern the cards are meant to stop.
- T1-N: both of C's first two wins over B and A name the same thing, clues left oblique and no tidy closing image.
  Against A, C won every scene; against B, a draw. So in this pilot the gain over a plain prompt came from the kit's
  files (bible, cards, briefs), and the record, checks, critic and revise added nothing a reader could see. One AI
  reader on six scenes settles nothing, as the pass lines said.
- The habit and phrase checks found almost nothing in any arm: with this model and the craft card, they are a floor,
  not a lever.
- Writers with cards put the sample lines straight into scenes (B 15 times, C 6). The copied-line check caught every
  one; the card template now says the lines are examples only.
- The record check's false alarms were mostly the writer's own notes after " -- ", objects the empty start block never
  placed, and "knows" lines naming two people. Fixed (V068-V071, proofs K36-K39): 17 problems to 5, all real record gaps.

Decision this informs: whether the full proof run is worth its cost. Not decided here; that is the owner's call.

After T1 (owner's "do 1", 4 Dec 19:52 UTC): the scene check now names any speaker with no card (V072, proof K40); on
the trial's arm C it names MARIT, PELL and GIBBIE in every scene they speak. The trial driver (kept with the owner's
runner) now writes the bible and cast list first, then one call per card, then C's record start block, and stops
before any scene if a main card is missing; record calls get 10,000 output tokens. Dry-run with a stand-in reader: 59
calls, every card written. Not yet run for real.

## Action beats in narration (NB1, 4 Dec 2026)
An outside reader of the Hesk story (written with the kit) said the narration was "he does that, she does this", with
no thought or feeling. Measured: share of narration sentences that open with he/she/they/it/I/we/his/her/their or a
character's name. Script: evidence/v0.4/action_beats.py.
- 10 Gutenberg novels: 0.13 to 0.47 over the whole book (mean 0.33). The line, 0.57, is the highest 90th-percentile
  60-sentence window among them, chosen before the checks below.
- Held-out, 6 other novels in 30-sentence windows (about a scene): 26 of 1,498 over the line (1.7%).
- AI-written scenes: trial T1 arm A 5 of 6 over, B 3 of 6, C 5 of 6; the Hesk story draft 1, 4 of 4 (0.59 to 0.74).
  The kit's own book-one novel draft (also AI-written, in a different style) is 0.28 over the whole book.
It ships on, as a may-fix note (craft rules 12 and 13 were added with it). It is a craft note, not an AI detector: it
says the narration is all action, which readers feel, and it can't tell who wrote it. Test V075, proof K43.

Two small fixes from writing the Hesk story: "Uses objects: none" in a brief now means no objects (V074, K42), and the
critic check accepts a quote that the revise round removed only when the revise log quotes it (V073, K41).

## Repeated devices (ND1, 4 Dec 2026)
The owner's reader of the Hesk story draft 2 put it at about 60% AI (draft 1 about 70%), and named what still gave it
away: phrases doubled for rhythm, neat realisations ("and knew"), the same moves several times. Measured: doubled
sentence openings, sentences that end as they begin, and realisation clauses, per 1,000 words (script:
evidence/v0.4/devices_measure.py; the kit's copy is storykit.devices).
- The line, 1.75, follows the same rule as NB1: the highest 90th-percentile 2,800-word window in the same 10 novels.
  The rule was fixed before; the AI numbers below had been printed before the line was computed.
- Held-out 6 novels: 7 of 352 windows over (2.0%). Realisations alone would fail (11.4% over its own line), so only
  the sum ships.
- AI-written: trial T1 arm A 0.0, B 0.36, C 1.09 (all under); Hesk draft 1 2.33, draft 2 3.79 (over). So it catches
  the literary register the redraft moved into, not plain AI prose. Draft 2 traded flat narration for these devices,
  as the reader said.
Ships as a story-level note in the report (not per scene; a scene is too short). The critic gets question 16 for the
same thing. Test V076, proof K44.
