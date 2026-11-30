# CharacterGuard v0.2: results
AI-made (Claude), 2026-11-12. All tests here were run by AI. No human has judged them yet.

v0.2 passes 5 of 6 scored lines. It fixes the two-character blind spot and now catches
generic or out-of-cast drift that v0.1 never flagged, but long runs of out-of-cast drift are still mostly missed (L7
fails) and the --gate would still stop many clean scripts (L3), so the gate is a warning, not a blocker.

## 1. What was wrong
Two outside AI reviews on 12 Nov found faults in v0.1.

Confirmed by reading the code and running it:
- With two judged characters, the gap is squeezed to at most 2.00. It can never pass the 2.16 flag line. So v0.1 catches nothing in a two-character cast.
- --gate stops on any flag. At 3.7% false alarms per block, nearly every real script would stop.
- The readers turned "The narrator: enters quietly." into a speaker. They also deleted [bracketed] words without saying so.
- One long speech became one oversized block.
- Modern or generic lines put under a character were never flagged. They are far from every voice, so the gap to the nearest other voice is small or negative. A probe with 4, 8 and 16 hand-written modern speeches raised no flag.
- The readers dropped 'ORLA (whispering): text' and Ink choice lines like '* [Yes] JOE: text'.

Confirmed in a test, then fixed: the voice model absorbing a run of drift. With about 800 words of off-voice paragraphs, the other drifted blocks became the character's "most typical" blocks.

Not confirmed: whether the reasons and the fix loop help a human writer. No human has looked.

## 2. What changed
- A. The gap is put on a scale that does not depend on cast size. Distances are divided by the spread of all block-to-voice distances in the script. The flag line was set again on the 7 calibration plays.
- B. --gate stops only on a strong flag. Every other flag is reported and does not stop the upload.
- C. A "Check the reading" section at the top lists what the readers could not read cleanly.
- D. A speech over 250 words is split at sentence ends into pieces of about 250 words. Each keeps its line number.
- E. Wording fixed: "no training on your project", "closest measured voice in this cast", "at least 1,250 words". The README states the gate's false-alarm odds and names the one flag the bundled example raises.
- F. A second score, "unlike anyone in this cast". It is the median distance from a block to the character's other blocks, set against the median and spread of that over the script. A block flags if the gap or this score passes its line. The median means drift under half of a character's lines cannot become the yardstick.
- G. Readers take 'NAME (direction): text' as NAME and strip an Ink choice's leading [..]. Labels like Narrator, Direction, Stage, Action, Description and Note are listed in "Check the reading".
- H. Reasons keep their numbers. Sample lines come from the character's most typical blocks (lowest "unlike anyone" scores).

Constants, set once on the 7 calibration plays (378 blocks), before any test run:

| Score | Flag | Strong |
|---|---|---|
| Gap | 1.82 | 3.02 |
| Unlike anyone | 1.80 | 2.25 |

Code fingerprint (first 16 of sha256): 1ca35ed4d9eaf4d5. A planned re-estimate step was removed because breaking it on purpose changed no test.

## 3. Results

| Line | Pass line | v0.1 | v0.2 | Pass? |
|---|---|---|---|---|
| Step 0: v0.1 re-run | match 9 Nov figures | 2.16, 3.7%, 78.5% | reproduced exactly (2.16, 3.7%, 78.5%) | yes |
| L1: planted other-character block, 4 held-out plays x 5 seeds | false alarms at most 10%, caught at least 50% | FA 3.7%, catch 78.5% | FA 6.25% (89/1424), catch 93.8% (122/130) | PASS |
| L2: two-character casts | FA at most 10%, caught at least 50% | 0% by construction | FA 5.9% (441/7426), catch 86.8% (634/730) | PASS |
| L6: out-of-cast block from another held-out play | FA at most 10%, caught at least 50% | not tested | FA 2.1%, catch 52.3% (68/130) | PASS (just) |
| L7: three out-of-cast blocks in a row | at least 50% of planted blocks flagged | not tested | 26.6% (97/365) | FAIL |
| L4 and L5: unit tests | all pass | not tested | 13 pass | PASS |
| L3: gate | reported only | stops on any flag | see below | not scored |
| L8: reviewer probe | reported only | not flagged | see below | not scored |

Notes on the table:
- L6: the gap score alone on the same scripts caught 8.5%. The new score is what makes the catch.
- L7: runs with at least one block caught were 42.3%. The gap alone flagged 10.4% of planted blocks.
- L4 and L5: each new test was broken on purpose and failed as it should. One weak spot: the sample-lines test still passes by luck of spacing when the sampler's preference is removed. It does fail when the preference uses the wrong yardstick.

### L3: the gate (reported only)
- On the 4 held-out plays with nothing planted, strong flags were 1, 4, 0 and 0. That is 5 strong flags in 284 blocks, 1.8%.
- The gate would stop 2 of the 4 plays.
- A 30,000-word script is about 120 blocks. At 1.8% per block, 1-(1-5/284)^120 gives about 88%. It would stop roughly 88% of the time.
- The planted-script estimate (0.1%, 2 of 2,707 real blocks, and 8.5% for a 30,000-word script) is biased low. Planting another play's lines widens the script's spread. That shrinks every real block's score. Quote the 1.8% figure.
- The bundled example: the Charles row 363 block is a strong flag, so --gate stops on the example.

### L8: reviewer probe (reported only)
Claude-written modern lines put under Charles in the bundled example.
- 8 modern speeches: 1 strong "unlike anyone" flag on them (MODERN 3 to MODERN 7).
- 16 modern speeches: 2 strong "unlike anyone" flags (MODERN 3 to MODERN 8, and MODERN 9 to MODERN 14).
- Before the change (amendment 1), neither run was flagged.
- Each run also showed the row 363 to row 447 flag, which was already there.

## 4. Readers
Parenthetical lines and Ink choice lines are now read. Narrator labels, rare speakers (seen once or twice), lines with two speakers and removed brackets are now listed under "Check the reading".

## 5. Limits
- AI-made tests only.
- The plays are Gutenberg plays, not game scripts.
- Planted drift is other real text, not a writer's slow drift.
- The L8 lines were written by Claude.
- No human judged the reasons or the fix loop. AI readers only. Human confirmation is pending.
- The last part of a character's lines, if under 150 words, is not checked.
- Place labels differ by format.
- The gate is not safe as a blocker.

## 6. What next
- Human readers on 20 flags.
- Real drift from an AI writer on a game script.
- A gate rule based on the number of strong flags per 100 blocks, set on calibration plays.
