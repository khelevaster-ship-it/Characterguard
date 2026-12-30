# First trial of three proposed writing checks: results (24 Dec 2026)
AI-made (Claude), judged by its author. Pass lines: PASSLINES_v0.6_trial.md (commit 361b256, before counting).
Script: evidence/v0.6/trial_measure.py (rules frozen in its own commit before the test half was run). Test half: 334
recent-model stories (EQ-Bench Creative Writing v3: Claude Opus 4, o3, GPT-4.5, Gemini 2.5 Pro, Kimi K2, DeepSeek R1,
GLM-4.5), 158 pieces of 9 Gutenberg novels and stories, 200 human creative-writing texts. Nothing here is in the tool yet:
all three stay notes or critic ideas.

## Corrections (24 Dec 2026, later the same day)
The verdicts and the 7.7 line stand. Two statements below were wrong and are struck here; the text is left as written.
Script: evidence/v0.6/recheck.py. Everything in this section was looked at after the result, so it proves nothing new.

1. **"The craft card's existing rules already keep it out" is not supported.** In trial T1 the arm with no kit (A, a plain
   prompt) had the lowest rate of the three. Narration only: A 0.0, B 2.0, C 1.2 per 1,000 words, on 0, 3 and 2 hits. The
   95% ranges overlap (A 0 to 2.5, B 0.4 to 5.9, C 0.1 to 4.2). Hesk drafts, narration only: 0.7 and 1.7, not 0.4 and
   1.0 (their dialogue had been counted as narration). Low numbers came with and without the kit, so nothing here says
   the kit caused them. These stories also differ from the benchmark stories in model, format and premise.
2. **The "human creative writing" set is not modern and not all fiction.** All 701 texts are the opening pages of Project
   Gutenberg books (pre-1919), front matter included, among them histories, magazines and presidential addresses. So the
   trial had no modern human fiction, and "separates modern human fiction from model fiction well" is withdrawn.

On 2,034 modern amateur stories (r/WritingPrompts, a random draw from the validation split of euclaise/writingprompts),
the frozen rule gives 4.7 per 1,000 words, and **20.2% of the stories are over the 7.7 line**. The check would have failed
on modern people too, by more than it failed on old novels. Models still use the device two to three times as often (11.0 and 13.9 in the two halves).

Gutenberg false alarms (test half): 17 of 158 pieces, from four of nine books: The Call of the Wild 8, Wuthering Heights 4,
A Tale of Two Cities 4, Pride and Prejudice 1. Jack London is high in the calibration half too (The Sea-Wolf 7 of 20,
White Fang 4 of 20). It follows action and landscape writing more than the century.

A hand look at 50 model hits found about 47 real trailing clauses. In the "human creative writing" set many hits were
"concerning", "owing" or Project Gutenberg's own notices.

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
  allowed). It separates modern human fiction from model fiction well, and old novels less well. **(Wrong: see
  Corrections 2.)**
- This project's own kit-written fiction is far under the line: Hesk drafts 1 and 2 at 0.4 and 1.0, trial T1 arms at
  0.0 to 2.0 per 1,000. The craft card's existing rules (plain beats, varied rhythm) already keep it out. **(Wrong: see
  Corrections 1.)**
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
