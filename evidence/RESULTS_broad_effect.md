# Does the kit improve habits it was never told about? Pilot results (26 Dec 2026, UTC)
AI-made (Claude), judged by its author against PASSLINES_broad_effect.md. 1,008 stories, all written after the lines were committed, none left out.

## Verdict
**Not passed.** By the table set in advance:
- **Small local models: no. The kit does worse than ordinary writing advice** (-0.24 of the gap, range -0.39 to -0.08, p 0.003) and crosses the
  harm line on very short sentences in both.
- **Older Claude models: over the line (0.59, range 0.13 to 1.04), but a harm line is crossed** and it needs a repeat on new situations.
- **Newest Claude models: nothing to reduce.**
- Together this is the table's last row, "undecided", whose next step is one more writing of every situation. **Not started:** the owner asked on 25 Dec to
  save usage. A third writing could not turn this into a pass for both kinds unless the small models' result reversed, which its range makes unlikely.

**What may be said:** on these habits, the kit given as a long guide in the prompt does not help two small (about 4 billion number) local models. Whether people prefer
its stories is a separate question with its own test (PASSLINES_people_pilot.md), not answered here.

## Where there is a gap to close
Plain stories (no guide), per 1,000 narration words. People = 2,184 modern amateur stories.

| | heavy nouns | comparisons | softeners | trailing clauses |
|---|---|---|---|---|
| people | 7.4 | 1.3 | 1.9 | 4.8 |
| claude-haiku-5-5 | 2.5 | 3.2 | 1.6 | 2.9 |
| claude-sonnet-5-6 | 1.1 | 0.6 | 1.5 | 3.2 |
| claude-haiku-4-5 (addition 1) | 9.1 | 2.0 | 4.3 | 8.8 |
| claude-sonnet-4-6 (addition 1) | 5.8 | 2.0 | 2.8 | 4.3 |
| Gemma 4 E4B (local) | 16.7 | 3.1 | 8.2 | 15.8 |
| Qwen3.5 4B (local) | 10.2 | 2.2 | 4.6 | 12.8 |

- **Newest two models: nothing to reduce** (one counted habit and none; the line needs two). The low trailing-clause rate that
  started this question is there with no kit at all, so it belongs to the model.
- Two older models have two counted habits each: comparisons and softeners.
- The small models have all three, and by far the widest gaps.

## Main comparison on the older two: kit against lookalike
Share of the gap to people closed beyond what ordinary advice closed, with 95% range and shuffling test:

| | kit against lookalike | kit against plain | lookalike against plain |
|---|---|---|---|
| claude-haiku-4-5 | 0.40 (-0.34 to 1.14), p 0.28 | 0.30 (-0.37 to 0.96) | -0.11 (-0.71 to 0.50) |
| claude-sonnet-4-6 | 0.77 (0.26 to 1.29), p 0.005 | 1.10 (0.35 to 1.86) | 0.33 (-0.39 to 1.05) |
| **both averaged** | **0.59 (0.13 to 1.04), p 0.015** | | |

The average is over the 0.25 line with its range above zero. It is **not a clean pass**:
- **A harm line is crossed.** The lines say no main habit may fall below three quarters of people's level. On claude-sonnet-4-6 the kit's
  heavy nouns are at 4.5, 62% of people's 7.4 (plain 78%, lookalike 82%). measure.py checks this only for habits with a gap and
  reported nothing; the written line is the stricter one and it counts.
- These two models were added after seeing the first count, so the result needs a repeat on new situations (addition 1).
- One of the two models shows nothing clear by itself.

## Main comparison on the small local models
| | kit against lookalike | kit against plain | lookalike against plain |
|---|---|---|---|
| Gemma 4 E4B | -0.12 (-0.28 to 0.04), p 0.12 | -0.11 (-0.29 to 0.07) | 0.01 (-0.14 to 0.17) |
| Qwen3.5 4B | -0.35 (-0.66 to -0.05), p 0.02 | -0.12 (-0.47 to 0.23) | 0.23 (-0.11 to 0.57) |
| **both averaged** | **-0.24 (-0.39 to -0.08), p 0.003** | -0.11 (-0.29 to 0.06), p 0.18 | 0.12 (-0.07 to 0.32), p 0.21 |

Minus means the kit left more of the gap open. The whole range is under the 0.25 line, and under zero. Neither guide clearly beats no guide at all.
- **Where it comes from:** Gemma wrote more heavy nouns with the kit (20.5 against 18.0; people 7.4), Qwen more comparisons (3.8 against 2.4; people 1.3).
- **Harm line crossed in both:** very short sentences by the frozen count rose by 58% in Gemma (9.2% against 5.8%) and by 81% in Qwen (19.4% against 10.7%); the
  line is a rise of half. Thought words did not fall, and no main habit is under three quarters of people's level (checked by hand).
- By the fairer count without speech tags: Gemma 8.9% against 6.1%, Qwen 15.8% against 8.6%, people 17.7%. These models start far **below** people, so here the
  rise goes toward people's level, unlike on the older Claude models. The harm line stays crossed as written.
- **Qwen repeats itself more with the kit:** five of 56 stories use one eight-word phrase four times or more (plain 1, lookalike 0), and one ran into the
  length limit and stops in mid-sentence. Looked for after the count. Without those five the result is the same (-0.35, -0.68 to -0.02).
- **The machine changed during the run.** The local runner had to be rebuilt for another processor, so the same seed no longer gives the same text to the
  letter. All of Qwen's lookalike and kit stories come from the rebuild, so its main comparison is clean. Gemma's lookalike and 13 of its kit stories
  come from the first build and 43 kit stories from the rebuild. On the 13 from one build the kit is level with the lookalike (0.01, -0.33 to 0.35), on
  the rest -0.13 (-0.36 to 0.10). That is too few to rule out some effect on Gemma. Plain stories of both models come from the first build.
- Test checks: no story had too little narration. The kit's phrase list shows fewer hits than plain in both (1.7 against 1.9; 0.5 against 0.9). Groups of three are lower
  with the kit in Gemma (0.7 against 1.4, p 0.01), which does not hold after correction.
- **No AI reader has compared the small models' stories.** That was planned and is on hold, to save usage.

## Side effects of the kit on the Claude models (against the lookalike)
- **Choppier prose, on the older two models.** By the frozen count, sentences of four words or fewer are 33% against 27% (haiku-4-5) and 33% against
  29% (sonnet-4-6); both hold after correction, both under the harm line (a rise of half). **That count was unfair:** it took in speech tags ("he said.") and set our
  half-dialogue scenes beside people's stories with half as much talk. Without tags (`short_sentences.py`): kit 27.3% and 25.9%, lookalike 20.4% and
  18.3%, plain 16.6% and 18.2%, people 17.7% in stories with as much dialogue. So these models start at people's level and the kit pushes them to about 1.5
  times it, 7.3 points over the lookalike (5.5 to 9.0). On the newest two there is no clear rise (15.7% against 15.6%; 19.5% against 18.7%).
- **More thought in the narration** (words like "wondered", "knew"): higher in all four models, 7.0 against 4.1 in sonnet-4-6; people 5.2. The kit asks for
  this (rule 12), so it is not an unseen habit. The harm line on lost thought is not crossed.
- **Shorter stories** in three of four models, by 58 to 151 words, and less dialogue in three of four.
- Trailing clauses fall in all four; clearly in haiku-4-5 (4.8 against 8.1) and sonnet-5-6 (2.6 against 3.7). Partly covered by the kit.
- "Not X, but Y" rose from 0.6 to 1.6 in haiku-4-5 against plain, though the kit tells writers to avoid it. The ordinary advice shows the same rise (1.5).
- Test check: groups of three do not differ clearly between kit and lookalike in any model, as expected. But the newest models use them two to three
  times as often as people (2.1 and 2.4 against 1.0), so the earlier note that this habit barely differs in fiction is out of date.
- The kit's phrase list: fewer hits than plain in three of four models, not in haiku-4-5 (0.37 against 0.32).

## AI readers (a first screen; reader claude-opus-5-6, 112 readings a model, both orders)
Kit chosen over the lookalike, 95% range by situation:

| | keep reading | more natural | speakers easier to tell apart |
|---|---|---|---|
| claude-haiku-4-5 | 67% (56 to 78) | 64% (53 to 75) | 56% (45 to 68) |
| claude-haiku-5-5 | 81% (74 to 89) | 80% (71 to 89) | 46% (34 to 57) |
| claude-sonnet-4-6 | 67% (55 to 78) | 48% (37 to 59) | 66% (55 to 77) |
| claude-sonnet-5-6 | 90% (83 to 97) | 72% (61 to 83) | 79% (67 to 90) |

A Claude reader judging Claude stories may simply share their taste. The preference is not explained by length: it holds among pairs of
about the same length. It says nothing yet about people.

On the cut openings made for the people pilot (claude-sonnet-5-6, first writing, about 410 words) the same reader chose the kit 89% (81 to 97) for keep
reading, 79% (65 to 92) for natural and 66% (49 to 83) for speakers, so cutting the scenes does not lose the preference.

## Which part of the kit makes prose choppy? (addition 2; 560 stories, none left out)
Very short sentences without speech tags, on the two older Claude models. Last column: how far the share falls when that part is taken out.

| Version | haiku-4-5 | sonnet-4-6 | falls by, both averaged (95% range), p |
|---|---|---|---|
| kit | 27.3% | 25.9% | |
| without the craft card | 22.7% | 23.8% | 3.3 (1.3 to 5.3), 0.002 |
| without rule 7 (vary lengths) | 25.0% | 23.1% | 2.5 (0.8 to 4.2), 0.007 |
| without the voice cards | 23.0% | 25.7% | 2.2 (0.3 to 4.1), 0.02 |
| without the cutting rules | 24.3% | 26.9% | 1.0 (-0.7 to 2.6), 0.23 |
| without rule 12 (let the character think) | 27.5% | 28.7% | -1.5 (-3.5 to 0.5), 0.13 |

**By the line set in advance (3.6 points): no single part is the cause.** The craft card and rule 7 do hold after Holm's correction, but each explains
less than half of the kit's 7.3 points. Either half of the kit alone still leaves prose choppier than plain (16.6% and 18.2%), so cutting one rule won't
cure it. The kit is unchanged. The newest Claude models don't show the problem and the small ones start below people's level, so a fix that suits
one kind of model could hurt another. No fix is being worked on now.
