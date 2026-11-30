# CharacterGuard v0.2.1: results
AI-made (Claude), 2026-11-12. All tests here were run by AI. No human has judged them yet.

v0.2.1 fixes the readers and the gate faults that the third and fourth outside reviews found,
keeps v0.2's detection results within a point or two, and still fails on long or flattening drift; the gate is now usable
because a reviewed flag can be accepted.

## 1. Why
Two more outside AI reviews of v0.2 came in on the evening of 12 Nov.
- A different maker's AI found no serious bug, but listed small faults in the readers and the gate.
- A fresh AI session tested the readers and the gate harder. It argued that 4 clean plays are too few to set a density line for the gate.

## 2. What changed
These are the changes from amendment 1 of the pass lines. They were written before any code change or run.
- R1. Readers now list every non-blank line they did not read as dialogue, with the reason, under "Check the reading first". This covers lines with no speaker, a Yarn option without a speaker, a bracket-only direction, and a screenplay transition such as CUT TO:. Names may start with an accented letter. A Yarn option like "-> Joe: No chance." is read as Joe. Ink "-> END" is taken out. A "#" is a tag only when no digit follows it.
- R2. The speaker column can be SpeakerID, CharacterID and similar. A column that differs on every row is never taken as the speaker. If fewer than two characters can be checked, the report still lists all of them.
- R3. The reader no longer shares a module list between calls.
- R4. The gate exits 2 when the script could not be checked at all. It stops only on strong flags that are not in an accepted list. The list is a file of reviewed flags kept beside the script, keyed by a hash of the block's text, and written by --accept-current. The density rule was dropped.
- R5. All dash forms count as one dash. "..." and the ellipsis character count as one full stop. This changes every score, so the four thresholds were set again on the 7 calibration plays, and L1, L2, L3, L6, L7 and L8 were run again.
- R6. The second score is now called "unlike their own other lines". The "generic or modern voice" sentence is gone.
- R7. Reasons show the count against the expected count, such as "3 here, about 0.2 expected". Pronouns and forms of address are skipped. The report says not to edit to these numbers. The report shows 3 reasons. The data copy keeps 6.
- R8. --out x.json no longer overwrites the report. The data copy is named <name>.voice.json.
- Docs. The README now says plainly what is missed (see Limits). The fix loop notes say their guard step used development code that is not shipped.

## 3. Thresholds before and after
Set once on the 7 calibration plays (378 blocks), by the same rules as v0.2, before any test run.

| Score | Flag, v0.2 | Flag, v0.2.1 | Strong, v0.2 | Strong, v0.2.1 |
|---|---|---|---|---|
| Gap | 1.82 | 1.83 | 3.02 | 3.02 |
| Unlike their own other lines | 1.80 | 1.80 | 2.25 | 2.25 |

Code fingerprint (first 16 of sha256): b361a2cfc556f9a3. The code was frozen before any L run.

## 4. Results

| Line | Pass line | v0.2 | v0.2.1 | Pass? |
|---|---|---|---|---|
| L1: planted other-character block | FA at most 10%, caught at least 50% | FA 6.25%, catch 93.8% | FA 6.25% (89/1424), catch 93.8% (122/130) | PASS |
| L2: two-character casts | FA at most 10%, caught at least 50% | FA 5.9%, catch 86.8% | FA 6.1% (457/7434), catch 84.2% (615/730) | PASS |
| L6: out-of-cast block from another play | FA at most 10%, caught at least 50% | FA 2.1%, catch 52.3% | FA 2.1% (28/1360), catch 51.5% (67/130) | PASS |
| L7: three out-of-cast blocks in a row | at least 50% of planted blocks flagged | 26.6% | 26.6% (97/365) | FAIL |
| G1: gate, empty accepted list, 4 clean held-out plays | stops at most 2 of 4 | stopped 2 of 4 | stops 2 of 4 | PASS |
| U1: unit tests | all pass, each fix broken on purpose | 13 pass | 24 pass | PASS |
| L8: modern lines written by AI (Claude) | reported only | see below | see below | not scored |

Notes on the table:
- L6: the first score alone (the gap) on the same scripts caught 8.5%. The second score is what makes the catch.
- G1: strong flags on the 4 plays were 1, 4, 0 and 0. That is 5 strong flags in 284 blocks. This is the same stop rate as v0.2. The fix is the accepted list, not fewer stops. A writer reviews a flag once, accepts it, and the gate lets it pass.
- U1: every fix was broken on purpose and its test failed. One test, V017, had to be tightened first (amendment 2). With a named speaker column the row-key guard was never reached. The test now also checks a table whose only name-like column is a row key.

### L8: modern lines (reported only)
AI-made (Claude) modern lines put under Charles in the bundled example.
- 8 speeches: 1 strong flag on them (MODERN 3 to MODERN 7).
- 16 speeches: 2 strong flags on them (MODERN 3 to MODERN 8, and MODERN 9 to MODERN 14).
- The 16-speech run also shows one new ordinary flag on a real Charles block (rows 185 to 205, score 1.82 against a line of 1.80).
- Both runs still show the row 363 to row 447 flag that was there before.

## 5. Limits
- AI-made tests only.
- The plays are Gutenberg plays, not game scripts.
- No human judged anything.
- Flattened or polished-pastiche drift is mostly missed. The fourth reviewer's own probes flagged 1 of 7 and 0 of 12 flattened blocks. Those probes were not re-run here.
- Long out-of-cast drift fails (L7).
- Scores are scaled across the whole script. One character's flags can move when another character's lines change.
- The example's strong flag is an in-character scene. It is a known false alarm.
- 4 clean plays are too few to give a gate rate.
- The fix loop's guard step needs code that is not shipped.

## 6. Next
- Human readers on 20 flags.
- A placebo arm for the fix loop: notes of the same length from a reader who does not have the character's lines.
- A real game script with known AI drift.

Checker's note (Claude, Opus): L1's harness sets its own flag line from the calibration plays, using gaps already rounded
to two places, so it reads 1.823 where the calibration file, from unrounded gaps, says 1.83. Both are the 95th percentile
of the same blocks; L1 is the same line v0.2 ran.
