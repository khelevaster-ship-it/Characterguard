# Pass lines: does the kit improve habits it was never told about? (pilot)
Written and committed 24 Dec 2026, before any pilot story was written. AI-made (Claude) for the owner, who asked for the
investigation and approved running it on 24 Dec. Full design: section 3 of the report given to him the same day.

## Question
Do stories written with the kit's craft card and voice cards show fewer AI habits **that the kit never mentions** than
stories written with ordinary writing advice of the same length?

## Frozen before writing
- **The kit:** characterguard/kit_files as at this commit (craft card of 14 rules, main-character voice card).
- **Situations:** evidence/broad_effect/packets.json, 28, four of each of seven kinds, adapted from people's prompts
  (r/WritingPrompts) by a helper model that was not told what is being tested. The same helper wrote the lookalike advice (526 words;
  the craft card is 529) and the lookalike sheet (121; the voice card is 113), told only to give ordinary class advice.
- **Counting:** evidence/broad_effect/measure.py and people.json. **Writing:** evidence/broad_effect/write_stories.py.

## Versions (one writing pass each; every story in a fresh session that sees only its own prompt)
1. **plain**: the material and the request.
2. **lookalike**: ordinary advice, plus two ordinary character sheets the same model filled in first.
3. **kit**: the craft card, plus two voice cards the same model filled in first.
28 situations, each written twice: 56 stories a version, 168 a model. Models: claude-sonnet-5-6 and claude-haiku-5-5 (Claude
Code, headless, effort medium, no tools or project files, the owner's subscription), Gemma 4 E4B and Qwen3.5 4B (local, temperature 0.8).

## Main score
Three habits the kit does not mention: heavy nouns (-tion, -ment, -ness, -ity), comparisons ("like a", "as if"), softeners
("almost", "barely", "seemed"), per 1,000 narration words. People's level is the mean of 2,184 modern amateur stories: 7.4,
1.3, 1.9. A habit counts for a model only if its plain stories are at least 25% above people. Each story's score is the
average of the counted habits, where 1 is that model's plain level and 0 is people's level.

**Main comparison:** lookalike minus kit, situation by situation, with a 95% range and a label-shuffling test, for each
kind of model (the two Claude models averaged; the two small models averaged).

## Lines
| Result | Decision |
|---|---|
| Fewer than two of the three habits are 25% above people in a model's plain stories | Nothing to reduce for that model. Its other versions are still written, for the readers. If this holds for every model: **stop**. |
| Kit closes at least 0.25 more of the gap than the lookalike and the 95% range is above zero, for both kinds of model, and no harm line is crossed | **Passes**: go on to the full kit against the same number of ordinary passes. |
| The same for one kind of model only | Reported as working for that kind only. |
| Kit beats plain (range above zero) but not the lookalike | Ordinary advice does it. The kit's design gets no credit. |
| The whole range of kit against lookalike is below 0.25 for both kinds | **Stop.** |
| Anything else | Undecided: a third writing of every situation, once, then decided. |

**Harm lines** (kit against lookalike, same model): thought words fall by a quarter or more; very short sentences (4 words
or fewer) rise by half or more; a main habit falls below three quarters of people's level.

## Checks on the test itself
- Groups of three should not differ between versions (they barely differ between AI and people). If they do, say so.
- The kit's phrase list should show fewer hits in the kit version than in plain; if not, the writer ignored the guide.
- Stories with under 200 narration words are left out and counted. Over 10% left out in any version: that model's result is
  marked unsafe.

## Also reported, never a pass
Trailing clauses (partly covered by the kit), sense words in the opening, contrasts, dialogue share, length, cost and tokens.
With several of these looked at, single ones may differ by chance (Holm's correction is used where a p-value is given).

## Readers (AI, a first screen only)
Kit against lookalike, same situation and writing, shown in both orders: which would you keep reading, which sounds more
natural, in which are the two speakers easier to tell apart. Reported with a 95% range. AI readers are weak judges of
fiction, and a Claude reader judging Claude stories shares their taste, so this says nothing final about people.

## Known limits, stated now
- People's levels come from amateur stories with other prompts, not from published modern fiction.
- The lookalike shares some good general advice with the kit (start late, trust the reader, vary pace, go easy on adverbs). That is the
  point of it, but it makes the comparison strict.
- The designer of the test knows the habits. The writers and the maker of the situations do not.
- Claude Code adds a few lines of its own to every Claude prompt. They are the same for all versions.
- Sanity check on old stories: with nothing changed the score moved by 0.01; with 30% of the three habits cut it moved by 0.67.

## Addition 1 (24 Dec 2026, after the two newest Claude models were counted; before any story below was written)
Both newest models were already below people on heavy nouns and softeners in their **plain** stories, so by the first line there is
nothing to reduce there and the main question can't be answered on them. Added, to ask it where a gap may still exist: two older
Claude models, **claude-haiku-4-5 and claude-sonnet-4-6**, with the same situations, prompts, counting and lines. They stand
as the "Claude" kind for the main comparison. The addition was made because of what the first count showed, so a pass on these two needs a
repeat on new situations before it is claimed.

## Addition 2 (25 Dec 2026 UTC, before any story below was written): which part of the kit makes prose choppy?
An outside review asked whether the kit swaps AI habits for a habit of its own. **The frozen count of very short sentences was unfair both
ways:** it counted speech tags left behind when dialogue is cut out ("he said."), and our scenes hold twice as much dialogue as the people's
stories. `short_sentences.py` leaves tags out. This fairer count was made after seeing the pilot, so it explains; it can't pass or fail anything,
and the frozen count and its harm line stay as they were. By it people write 15.6% (17.7% in stories with as much dialogue as ours), and
the kit 27.3% and 25.9% on the two older Claude models (lookalike 20.4% and 18.3%, plain 16.6% and 18.2%). On the two newest models the kit adds nothing clear.
- **Test:** the same 28 situations, two writings, the same filled voice cards, on the two older models, with one part taken out:
  the whole craft card; the voice cards; rule 7 (vary lengths); rule 12 (let the viewpoint character think); the cutting rules (4, 8, 9, 10, 11, 13).
- **A part is named as a cause** if taking it out lowers the share by at least 3.6 points (half of the kit's 7.3 over the lookalike), averaged
  over both models, with Holm's correction over the five holding at 0.05. If none does, the answer is "no single part".
- This only finds a cause. The kit is not changed here. Any fix is tested later on new situations, against the present kit, and must not lose
  the AI readers' preference.

## Addition 3 (same time): two questions, kept apart
"Does the kit reduce habits it was never told about?" and "Do people prefer what it writes?" are separate questions. The first plan let human readers in
only if the first passed; that was wrong, since a kit can fail one and pass the other. The human pilot now runs whatever the first answer is. Its own lines
are committed before its page is shared. Everything decided above for the first question stays.
