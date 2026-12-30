# Tease-then-reveal check: results (24 Dec 2026)
AI-made (Claude) and judged by its author. Pass lines: PASSLINES_v0.5_reveal.md (committed 6ad9f45, before any counting).
Script: evidence/reveal_calibration.py. Data: the same texts as the v0.3 flags (acmc/multi_domain_ai_human_text, English,
no attacked rows, 150+ words): calibration 18,155 human, 1,378 recent chat model, 7,558 older model texts; test 7,186
human, 512 recent, 3,077 older.

## Verdict: FAILED (R1). It stays as a note to the writer only.
In these texts people use the shape more than the models do, so it cannot count toward calling anything AI. Its notes
never set a flag, the exit code, or the cast-wide "AI habits" note.

| Test split, per 1,000 words (share of texts with at least one) | People | Recent chat models | Older models |
|---|---|---|---|
| All reveals | 0.056 (2.3%) | 0.013 (0.4%) | 0.042 (1.4%) |
| Short (3 words or fewer after is/was) | 0.011 (0.5%) | 0.013 (0.4%) | 0.009 (0.3%) |
| Long | 0.044 (1.9%) | 0.000 (0%) | 0.033 (1.1%) |
| "The catch?" question form | 0.001 (0.0%) | 0 | 0 |

- **R1 (flag line):** the 95th percentile of human calibration texts is 0 (2.7% of them had any hit), so by the rule set
  beforehand the line is "any hit in 150+ words". Test: people flagged 2.3% (line: at most 7%, met); recent models
  flagged 0.4%, 2 texts of 512 (line: at least 20%, **missed by far**).
- **R2 (short against long):** the owner's guess was that short reveals are the bigger giveaway. On the test split recent
  models use short ones at 1.2 times the human rate and long ones not at all, which leans his way, but it rests on 2
  texts. On the calibration split it goes the other way: people used short reveals 6 times as often as recent models
  (0.013 against 0.002). **The numbers do not support the guess; they don't clearly refute it either.**
- **R3 (Sheridan, 1777):** no character noted after a fix (below); before the fix 1 (line: at most 1). Passes.
- **R4:** 83 tests pass; the 8 new habit tests (R01-R08) and the story-kit test (K45) each fail when broken on purpose.

The two recent-model hits (both Claude Sonnet 4, reviews): "What really sets this place apart is the thoughtful design."
and "What makes this book particularly powerful is its legal precision." Human hits came most from finance (11% of texts,
few texts), forum questions and answers (6.8%) and reviews (3.8%).

## Changes after the test run (stated so nothing is hidden)
- Sheridan's "What a difference there is between you" was a false hit, so exclamations starting "What a/an" are now
  skipped. The test split was re-run once with the fix: people 2.3%, recent 0.4%, older 1.4% (unchanged to one decimal).

## Honest limits
- These texts are essays, reviews, abstracts, forums and news written by models up to 2025. The punchline style the owner
  noticed is common in recent chat models' casual posts, which this data barely has. A test on that kind of text (human
  posts against model posts on the same topics) is the next step if the owner wants one; no claim is made either way.
- English only. Not an AI detector and not tuned against one.
