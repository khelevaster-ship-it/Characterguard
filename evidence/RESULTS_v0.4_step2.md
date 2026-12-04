# CharacterGuard v0.4, step 2: the story-writing kit as files (results)
AI-made (Claude), 2026-12-04. Nothing here is a proof run; the pass lines for the kit's proof (PASSLINES_v0.4.md, plan
step 1) are not written yet, and no claim about the kit's writing is made.

Plan: Fable (API, high effort) wrote the rebuild plan in two passes on 4 Dec 2026, after the owner asked for CharacterGuard
to become "a way for a person to have their agent write their entire story and have it sound human and each npc be
distinct", then added writing quality, plot-hole and contradiction checks and creating the voices. Step 2 is "the kit as
files only: guide, craft card, templates, cast grid, fixed audition scenes, record format, critic checklist, kit new".

## What was built
- AGENT_WRITE.md: the steps the AI helper follows (setup, questions, outline with approval, casting, scene loop with one
  revise round, every ten scenes, end of story).
- characterguard/kit_files/: CRAFT.md (craft card), CRITIC.md (checklist; quotes lines, no score), AUDITIONS.md (casting:
  a life, then a voice; the cast grid; three auditions on seven fixed scenes), and the story templates (bible, record
  format, cast grid, voice card, scene brief, open questions, settings).
- `python -m characterguard.kit new FOLDER "Title"`: makes a story folder; refuses a folder that has anything in it.
- Outline questions from the StoryScope study (arXiv 2604.03136): a subplot, the theme never stated, an ending that
  costs something. Craft card item 4 (emotion shown through the body) from the same study.

## Plan step 0 notes
- RESULTS_v0.3.md wording fixed: "about 2.3 times as common (by mean rate)", matching its own figures.
- `meaning.py`: core.py imports it only when a caller sets `meaning=True` (default False); the file does not ship. No
  shipped path reaches it. Left as is.
- Not done yet from step 0: timing the engine on a long story; reading slop-guard and slop-forensics' code; trying
  Fast-DetectGPT. The AI habits pull request is not merged (waiting for the owner's word).

## Tests (V034 to V042) and their proofs
| Break | Test that failed |
|---|---|
| K1 a template file removed | V034 folder has every file the guide names |
| K2 title not written | V035 title goes in the bible |
| K3 overwrite guard removed | V036 never overwrites |
| K4 AUDITIONS.md removed | V037 guides the writing guide names exist (and V041 errors: it reads the guides) |
| K5 "Always says" line added to the voice card | V038 no always-says list |
| K6 a "Score: N out of 10" line added to CRITIC.md | V039 critic gives no score |
| K7 "Never do a second round" changed | V040 one revise round |
| K8 "passes as human" added to the guide | V041 no detector or human claims |
| K9 the `claims:` entry dropped from the record format | V042 record template names every entry kind |

## Trial (not a proof)
A fresh AI session with only the repository and a one-paragraph premise follows AGENT_WRITE.md. Its report: TRIAL_step2.md.

## Observation (4 Dec 2026 16:46 UTC, owner's screenshot): surface checks don't change a detector's answer
A 254-word social post written entirely by Claude, revised to clear `characterguard.habits` (one antithesis hit, which
was a quotation of the pattern itself; sentence spread 0.64 and paragraph spread 0.57, both in the human range), was rated
"100% AI" by Pangram 4.1. One text, so not a measurement; it matches the plan's rule that the kit makes no detector claim
and that "sounds human" is judged by people only.
- 16:53 UTC: a second Claude-written post in the owner's register (told in order, concrete details, uneven lengths, a
  disclosure line; habits check clean but for a quotation of the pattern) was rated "100% AI GPT" by another online
  checker (owner's screenshot). Two texts, two detectors, both 100%: style-level changes did not move either.
  Owner's read: parentheses and over-explaining. Added to the craft card as a writing-quality rule (item 10), not as a
  detector fix.
- 17:01 UTC: the owner hand-edited the second draft (reworded, removed the parentheses and the disclosure line). An
  online checker still rated it AI; Gemini, asked "is this AI or human", gave 96% human. An AI reader and a detector
  disagreeing on the same text is why the plan lets AI readers screen but never settle "reads human". Gemini's one
  criticism (the arc is too tidy: set-up, test, tool, vision) matches StoryScope's finding that AI stories cluster in
  shape; added as critic question 12.
- Procedure (owner, 17:02 UTC): any detector reading is taken on the text without its disclosure line (a line saying an
  AI helped is itself flagged); every published copy carries the disclosure. Applies to the planned X1 line too.
- 17:13 UTC (owner's screenshots): the last-test draft (Claude-written from the owner's edit, all lowercase, habits check
  clean but for a quotation of the pattern) was read as "80-85% human" by an AI reader, 0% AI by QuillBot, and 100% AI by
  Copyleaks (every line, 6 flagged "AI phrases"). Three readers, opposite answers. The style-led ones (QuillBot, the AI
  reader) were fooled; the ones that read deeper (Copyleaks, Pangram earlier) were not. Lessons taken: casing, punctuation
  and slang count for nothing as evidence; the evenness flags were measured on default model text, not on model text told
  to sound casual, so their catch rates may be high for that case; the post's overall shape survived the casual rewrite.
  Planned: a styled-AI test set, a phrase flag built from counts with a cushion against small numbers, and a fix so a
  quoted example of the pattern is not counted.

## Fix (4 Dec 17:25 UTC): a quoted mention of the pattern is not a use
Both post drafts' only antithesis hit was the phrase "its not X, its Y" quoted while talking about it. A quoted span holding
both stand-ins X and Y is now skipped; quoted dialogue is still checked. Test V043; proof B10: the skip undone, V043 fails.

## Styled-AI test (4 Dec 17:45 UTC; owner approved the spend 17:15): numbers don't catch styled short posts
25 Claude posts from the owner's notes (9 in his voice with a sample, 8 "sound human", 8 plain), $1.30. Every flag we have
plus five new signals (word variety, small-word chains, GPT-2 predictability, surprise spikes, beginning/middle/end change)
put 19 of 25 inside the human range; any-flag 6 of 25, near the human false-alarm rate. On the 10,800-text set the best new
signal is surprise spikes (0.80 separation, needs a small language model) and the best without outside code is small-word
chains (0.77). What reading finds instead: quirks applied perfectly, a punchy closing line on every post, little maxims, and
every note fact used in order. Full table and files: project notes characterguard_2026-12-04/styled_test/RESULTS_styled_test.md.
