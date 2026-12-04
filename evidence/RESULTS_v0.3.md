# CharacterGuard v0.3 (AI habits check): results
AI-made (Claude), 2026-12-04. All runs here were made and judged by AI. No person has judged them yet.
Pass lines: PASSLINES_v0.3.md (written 16:10 UTC, before any test-split run). Flag lines frozen in commit 6cf7d3b,
before the test split was read.

**3 of 4 scored lines pass; the one Gemini called "highest leverage" fails.** Antithesis is about 2.3 times as common (by mean rate) in
recent chat models' texts as in human ones, but a per-text flag on it catches only 1 in 6 of them. Even sentence and
paragraph lengths separate far better. So the check lists every antithesis sentence (useful for fixing a draft), and its
strongest signal is evenness, which applies to prose of five sentences or more, not to short game lines.

## Data
acmc/multi_domain_ai_human_text (Hugging Face, CC BY 4.0), English, no attacked rows, texts of 150+ words.
Calibration = `small_train` (18,155 human, 1,378 recent chat model, 7,558 older model texts).
Test = `test` (7,186 human, 512 recent chat model, 3,077 older model texts). "Recent" = Claude Haiku 4.5, Claude
Sonnet 4, GPT-4.1, GPT-5 nano, GPT-4o, Gemini 2.5 Flash, DeepSeek V3, Qwen Max, Llama 3 / 3.3, Gemma 2.

## Flag lines (calibration only)
| Measure | Flag line | Human median | Recent median |
|---|---|---|---|
| Antithesis per 1,000 words | above 3.0 (human 95th percentile) | 0.0 (mean 0.43) | 0.0 (mean 0.89) |
| Paragraph-length spread, 3+ paragraphs | below 0.288 (human 5th percentile) | 0.647 | 0.295 |
| Sentence-length spread, 5+ sentences | below 0.315 (human 5th percentile) | 0.640 | 0.378 |

## Lines (test split, run once)
| Line | Needed | Result | |
|---|---|---|---|
| H1 antithesis | human at most 7%, recent at least 20% | human 5.5%, recent **15.6%** (older models 8.7%) | **fails** |
| H2 paragraph evenness (texts with 3+ paragraphs) | human at most 7%, recent at least 20% | human 5.0%, recent 44.4% (older 60.4%) | passes |
| H3 sentence evenness | human at most 7%, recent at least 20% | human 5.1%, recent 33.4% (older 29.3%) | passes |
| H4 Sheridan with `--ai-habits` | at most 1 character flagged | 0 of 4 (rates 0.0 to 0.34 per 1,000) | passes |
| H5 tests | all pass; each new test fails when broken | 33 of 33 pass; proofs below | passes |

Any of the three flags: human 13.3%, recent 56.2%, older 40.1%. Antithesis has a mean rate about 2.3 times the human one
on test (1.03 against 0.46 per 1,000 words), and 24% of recent texts have at least one against 17.5% of human texts:
the habit is real but thinly spread, so a single text rarely shows enough of it to flag.

By model (recent, test; A = antithesis, P = paragraphs, S = sentences, share flagged):
| Model | n | A | P | S | any |
|---|---|---|---|---|---|
| Claude Haiku 4.5 | 25 | 0.00 | 0.00 | 0.56 | 0.56 |
| Claude Sonnet 4 | 23 | 0.13 | 0.30 | 0.17 | 0.39 |
| DeepSeek V3 | 18 | 0.17 | 0.00 | 0.22 | 0.28 |
| Gemini 2.5 Flash | 60 | 0.22 | 0.07 | 0.20 | 0.38 |
| Gemma 2 9B | 53 | 0.15 | 0.32 | 0.30 | 0.53 |
| GPT-4.1 | 45 | 0.16 | 0.16 | 0.09 | 0.29 |
| GPT-4o (two source labels) | 99 | 0.15 | 0.30 | 0.29 | 0.60 |
| GPT-5 nano | 19 | 0.05 | 0.00 | 0.47 | 0.53 |
| Llama 3 70B / 8B / 3.3 70B | 61 / 73 / 13 | 0.10 / 0.19 / 0.15 | 0.43 / 0.41 / 0.08 | 0.48 / 0.51 / 0.23 | 0.74 / 0.84 / 0.46 |
| Qwen Max | 23 | 0.35 | 0.00 | 0.43 | 0.65 |
Groups are small (13 to 99 texts); read them as rough.

## Where it misleads (test, share of human texts flagged, by kind of text)
- Sentence evenness: academic abstracts 17%, news 16%, essays 12%. Formal prose is even by nature.
- Paragraph evenness: essays 35%. Student essays are built in even paragraphs.
- Antithesis: finance 33% (3 texts of 9), reviews 22%, essays 15%. Argument and opinion use it.
So on essays and abstracts, a flag is weak evidence. Game dialogue was not in the data at all.

## What the check does with this
- `--ai-habits` (off unless asked) adds an antithesis section per character to the voice report. It never changes the
  voice flags or `--gate`. Evenness is not used on scripts: dialogue lines are short and uneven by nature, and the
  evenness lines were set on prose.
- `python -m characterguard.habits FILE` checks one text (a draft post, a page of generated lore) for all three.
- In code, `habits.unlike_own(new_line, own_lines)` lets a live line generator ask whether a new line uses antithesis
  when the character's own lines rarely do, so an orator who really talks that way is left alone.

## Proofs (each new test, with its feature broken on purpose)
| Break | Tests that failed |
|---|---|
| B1 finder returns nothing | V025 finds each form, V028 own lines decide, V032 character listed, V033 one text alone |
| B2 exclusions removed (concessions, hedges, "No, not now") | V026 leaves plain lines alone |
| B3 evenness lines set to 0 | V027 evenness |
| B4 switch ignored (section always added) | V029 switch off by default |
| B5 `--ai-habits` stops `--gate` | V030 never changes the gate |
| B6 antithesis flag line 0.1 | V031 play by people not flagged |
| B7 own lines ignored for live lines | V028 own lines decide |
| B8 cast-wide note removed | V032 character listed |
| B9 stand-alone check always exits 0 | V033 one text alone |
V030's first version compared the gate with and without the switch on the bundled play, where the gate already stops:
B5 did not fail it. It was rewritten to compare on a passing gate, and then B5 failed it.

## Known misses
- "We don't fight for gold — we fight for the ones we lost": a correction that starts with a new subject other than it,
  that, this, they, he, she, you or I is not caught. Found while writing the tests, after the test run; not changed, so
  the measured figures stay true.
- English only. Sarcasm, quotes and characters reading text aloud are counted like any other line.

## What was not shown
- Nothing here says what any AI detector (Pangram or another) looks for, or whether removing these habits changes its
  answer. Pangram's published report describes a neural classifier trained on hard examples, not a list of patterns.
- The 2026 Mandarin study (2.5 to 9.2 times the human rate) is the closest outside measurement of the habit. English
  figures here are the only English ones we found.
