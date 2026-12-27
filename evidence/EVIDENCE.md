# Evidence index
Every result below is AI-made (by Claude) and judged by its author; no person has judged the flags yet. Pass lines were
written before each run and failures are kept.

| Claim | Measured result | File |
|---|---|---|
| Names the right speaker from 1,000 words (7 plays) | 78.9% (SVM 71.7%, mpnet 76.0%) | RESULTS_v0.1.md, line 1 |
| Same from 250 words | 60.0%, a tie with SVM and mpnet | RESULTS_v0.1.md, line 1 |
| Catches a block in the wrong voice | score 0.905 (SVM 0.960, no reasons) | RESULTS_v0.1.md |
| Another character's lines planted (4 held-out plays) | 93.8% caught, 6.3% false alarms | RESULTS_v0.2.md |
| Same, cast of two | 84.2% caught, 6.1% false alarms | RESULTS_v0.2.md |
| Out-of-cast drift, one block | 51.5% caught, 2.1% false alarms | RESULTS_v0.2.md |
| Out-of-cast drift over three blocks | 26.6% flagged: fails the 50% line | RESULTS_v0.2.md |
| `--gate` on clean held-out plays | see G1 | RESULTS.md |
| AI habits: antithesis flag (optional check) | recent chat models 15.6% flagged, people 5.5%: **fails** our 20% line | RESULTS_v0.3.md |
| AI habits: even sentences / paragraphs | recent 33.4% / 44.4%, people 5.1% / 5.0% | RESULTS_v0.3.md |
| AI habits: tease-then-reveal ("The real difference is trust.") | recent chat models 0.4% flagged, people 2.3%: **fails** our 20% line; a note only | RESULTS_v0.5_reveal.md |
| Fixing lines with its help | helps a writer without the lines; loses to one with them | ../docs/FIX_LOOP_PROCEDURE.md |
| Story record: 40 planted contradictions in a test story | 40 caught, 0 false | RESULTS_v0.4.md |
| End of story: 10 pay-offs removed | 10 listed | RESULTS_v0.4.md |
| Voice check against a 1,250-word bank (6 held-out plays) | FAILED: 32.1% caught at 9.1% false alarms; off by default | RESULTS_v0.4.md |
| Casting distance on 420-word auditions; sound-alike pairs | FAILED (70.7% of 75%; 41.7% of 50%) | RESULTS_v0.4.md |
| Trial T1 pilot: 6 scenes, three arms, AI readers | full kit beat a plain prompt 6/6, tied kit files 3/6; speaker naming 11, 12, 8 of 12 (C ran with half its cards) | RESULTS_v0.4.md |
| Story engine, the ledger (1,000 test worlds, no AI) | 7 of 7 marks passed: nobody knows what they couldn't have learned, every cause comes first, same seed same record | RESULTS_story_ledger.md |
| Story engine, promises to share food (same worlds) | 4 of 7 marks passed. **Failed:** nearly everybody gets one some time; too few end in a death or a parting; the wording and the need rarely part | RESULTS_story_ledger.md |
| Story engine, random proposals from outside (200 worlds) | 4 of 4 marks passed: 0 impossible ones accepted, 29,443 of a kind nobody planned carried out | RESULTS_story_ledger.md |
| Story engine, wants that last (300 test worlds, no AI) | 8 of 10 marks passed. **Failed:** grudges end in too few ways; one record of 300 was over 1 MB | RESULTS_wants.md |
| Story engine, more than food: love, leaving, crafts, sickness (200 test worlds, no AI) | 10 of 11 marks passed. **Failed:** 3 findings where a recovery was never written down. Cost: 18.7% fewer people alive than in the world as it was | RESULTS_lives.md |

Pass lines: PASSLINES_v0.1.md, PASSLINES_v0.2.md, PASSLINES.md (v0.2.1), PASSLINES_v0.3.md, PASSLINES_v0.4.md, PASSLINES_story_ledger.md, PASSLINES_wants.md, PASSLINES_lives.md.
