# First trial of three proposed writing checks: pass lines, written BEFORE any counting
AI-made (Claude), 2026-12-24 22:45 UTC. Asked for by the owner (24 Dec 22:39 UTC, "lets run some tests") on an outside
review that proposed ten checks and named a small first trial: 1 and 2 in dialogue, 4 in narration. All three stay
advisory notes during the trial, whatever the result.

## The checks
- **T1 (review check 1): concession openers in replies.** A reply that opens by approving the other speaker and then
  objects: "You make a fair point. You still owe me for the last sack." Counted in code: the share of dialogue replies
  that open with an approving phrase (fair point, fair enough, good point, you're right, that's true, true, I understand,
  I hear you, I see, point taken, granted, agreed, I appreciate) AND contain a turn (but, still, yet, though, however)
  in the same reply. Unit: per 100 replies, texts with 10+ replies. The approving opener alone is reported too.
- **T2 (review check 2): a vague line answered too precisely** ("He's back." "I'll take Oru his supper."). This needs a
  reader to know who could be meant; code cannot count it. Trial: a critic question tested on planted cases, see T2 below.
- **T4 (review check 4): trailing action clauses in narration.** "Mara crossed the yard, dragging the sack, scattering
  grain behind her." Counted in code: a comma followed by an -ing word that is a verb (thing/morning/during and the like
  excluded, and words of 4 letters or fewer), in narration only (quoted speech removed). Unit: per 1,000 narration words,
  texts with 300+ narration words.

## Data (split before counting; nothing in the test half is opened until the rules are frozen)
- Recent models: EQ-Bench Creative Writing v3 outputs (Hugging Face Disya/eq-bench-creative-writing-v3; licence not stated,
  used for measurement only, no text ships): Claude Opus 4, o3, GPT-4.5, Gemini 2.5 Pro, Kimi K2, DeepSeek R1, GLM-4.5,
  about 96 stories each. Split by prompt: even-numbered prompts calibrate, odd-numbered prompts test.
- People, two sets, judged separately: (a) 18 Project Gutenberg novels and stories cut into 1,000-word pieces (at most 20 a
  book), books split alternately into calibration and test; (b) the human creative-writing texts in
  acmc/multi_domain_ai_human_text (its own small_train for calibration, test for test).
- Also reported, not part of any pass line: this project's own kit-written fiction (trial T1, the Hesk drafts), as
  "passages that already pass the current rules".

## Lines (test half, run once)
- **T1 and T4:** flag line = the 95th percentile of calibration human texts (both human sets pooled). Pass: each human
  set flagged at most 7%, recent-model stories flagged at least 20%. The same bar as the earlier flags.
- **T2:** 10 planted vague-reference exchanges and 10 matched exchanges where a look, a name or a shared plan settles it,
  written before the critic question is tried. Pass: the question finds at least 8 of 10 planted and flags at most 2 of
  10 settled ones. AI-made cases read by an AI critic: a check that the question is clear, not proof it helps readers.
- If a line fails, the result is kept and the check stays a critic question or is retired (as with v0.5).
