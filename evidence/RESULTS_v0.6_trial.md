# First trial of three proposed writing checks: results (24 Dec 2026)
AI-made (Claude), judged by its author. Pass lines: PASSLINES_v0.6_trial.md (commit 361b256, before counting).
Script: evidence/v0.6/trial_measure.py (rules frozen in its own commit before the test half was run). Test half: 334
recent-model stories (EQ-Bench Creative Writing v3: Claude Opus 4, o3, GPT-4.5, Gemini 2.5 Pro, Kimi K2, DeepSeek R1,
GLM-4.5), 158 pieces of 9 Gutenberg novels and stories, 200 human creative-writing texts. Nothing here is in the tool yet:
all three stay notes or critic ideas.

## Verdicts
| Check | Test result | Pass line | Verdict |
|---|---|---|---|
| T4 trailing action clauses in narration ("crossed the yard, dragging the sack, scattering grain") | recent models 57.8% flagged; human creative writing 2.0%; Gutenberg 10.8% | models at least 20%, each human set at most 7% | **fails** on the Gutenberg set only |
| T1 concession openers in replies ("Fair point. But you still owe me") | recent models 0.3% of stories; people 0% | models at least 20% | **fails**: too rare to count |
| T2 vague line answered too precisely (critic question, 20 planted cases) | 6 of 10 planted found, 0 of 10 settled ones flagged | at least 8 found, at most 2 false | **fails** on finding |

## T4, trailing action clauses (the strong one)
- Per 1,000 narration words (test): models 11.0 on average, Gutenberg 3.5, human creative writing 2.1. Flag line 7.7 (the
  95th percentile of calibration human texts).
- By model, stories over the line: GPT-4.5 91%, Gemini 2.5 Pro 79%, DeepSeek R1 79%, GLM-4.5 71%, Claude Opus 4 46%,
  o3 21%, Kimi K2 17%.
- Why it fails: 19th-century narration uses the device too (10.8% of Gutenberg pieces over the line, against 7%
  allowed). It separates modern human fiction from model fiction well, and old novels less well.
- This project's own kit-written fiction is far under the line: Hesk drafts 1 and 2 at 0.4 and 1.0, trial T1 arms at
  0.0 to 2.0 per 1,000. The craft card's existing rules (plain beats, varied rhythm) already keep it out.
- One change on calibration before freezing: participles straight after a speech tag ("said I, laughing") are skipped.

## T1, concession openers
In whole stories with 10+ replies, an approving opener followed by a "but/still/yet" in the same reply appeared in 1 of
288 model stories and none of the human ones. An approving opener alone: models 5.2%, Gutenberg 1.9%, human creative
writing 0%. The count can't tell a dispute from friendly talk, and the habit is too rare in these stories to measure.
The review's pattern may live in argument scenes the kit's agent writes, not in these benchmark stories; no claim either way.

## T2, vague line answered too precisely
Two separate AI critics (Claude Sonnet), each shown 10 cases with no pair seen together. Missed: the horse case and the
hammer case (the reply gave a reason), the key case (the grain warning) and the inn case ("never trust a man who mends
pots"). The question listed "the reply's own reasoning out loud" as something that settles it, and the critics took it:
a reply that guesses and explains its guess passed. That is a fault in the question's wording. A reworded question needs
new cases, so it is not re-tried here. All cases are AI-made and AI-read: this checks that the question is clear, not that
it helps readers.

## What this suggests (not decided)
- T4 is worth a narration note in the story kit, with a line set on modern human fiction rather than 19th-century novels,
  if the owner accepts that the old-novel set fails. It would need a fresh test set to claim anything.
- T1 is not worth a code check. It could be a critic question for argument scenes.
- T2 could be retried as a critic question that treats a spoken guess as unsettled unless the scene shows it was right.

Data note: the EQ-Bench outputs state no licence; they were used for counting only and no text from them ships.
