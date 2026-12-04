# CharacterGuard v0.3 (AI habits check): pass lines, written BEFORE the check was run on any test data
AI-made (Claude), 2026-12-04 16:10 UTC.

Why: an outside AI chat (Gemini) suggested that writing AIs keep "deeper syntax habits" that style matching does not
remove, naming two: the "binary antithesis" ("it's not X, it's Y", "doesn't X, it just Y") and paragraph symmetry
(paragraphs of near-equal length). A social post drafted by Claude that morning used the first one twice. Treated as a
lead, not a fact. What was checked first (web, 4 Dec): Wikipedia's "Signs of AI writing" lists "negative parallelisms"
("not only ... but", "it is not just about ..., it's ..."); a 2026 study of Mandarin found models use the matching
construction 2.5 to 9.2 times as often as people. No English frequency study was found, and Pangram's own report
describes a neural classifier trained on hard examples, not a list of patterns, so no claim is made about what any
detector looks for.

## The change (only this)
A separate, optional check, `--ai-habits` (off unless asked), plus a stand-alone `python -m characterguard.habits FILE`
for a single text (a generated NPC line, a draft post). Standard library only. It finds:
1. Antithesis: a negated statement corrected in the same or the next sentence ("not X, it's Y", "isn't X. It's Y.",
   "doesn't X, it just Y", "not only/just X but Y", "not because X, but because Y", "less X, more Y").
2. Paragraph symmetry: for a text of 3+ paragraphs, how even their lengths are; and how even its sentence lengths are.
Each finding quotes the sentence. Nothing in the existing voice check changes.

## Data
acmc/multi_domain_ai_human_text (Hugging Face, CC BY 4.0), English, no attacked rows. Its `small_train` split is the
calibration set (flag lines set there only); its `test` split is run once, after the code and flag lines are frozen.
"Recent chat models" means: claude-haiku-4.5, claude-sonnet-4, gpt-4.1, gpt-5-nano, gpt-4o, gemini-2.5-flash,
deepseek-v3, qwen-max, llama3 (8b/70b/3.3-70b), gemma2-9b-it. Older models are reported separately.

## Lines (test split, run once)
H1. Antithesis rate (per 1,000 words), flag line = the 95th percentile of human texts in calibration. On the test split:
    human texts flagged at most 7%; recent chat model texts flagged at least 20%. Also reported by domain.
H2. Paragraph evenness, flag line = the 5th percentile of human texts with 3+ paragraphs in calibration (lower =
    more even). Test: human at most 7%, recent chat models at least 20%. If it fails, it is NOT shipped in the check.
H3. Sentence-length evenness, same rule as H2. If it fails, it is NOT shipped.
H4. The bundled Sheridan play (people, 1777): with `--ai-habits`, at most 1 character is flagged for antithesis.
H5. The bundled tests (V001-V024) still pass, and the new tests each fail when their feature is broken on purpose.

## Honest limits, stated beforehand
- The data is mostly essays, abstracts, web and forum text, not game dialogue. No AI-written game script was tested.
- People use antithesis too (orators, preachers, Sheridan). A flag means "this text leans on the habit more than 95% of
  the human texts we measured", never "an AI wrote this".
- This is not an AI detector and is not tested against one. Removing these habits is a style fix; it is not shown to
  change what any detector says.
