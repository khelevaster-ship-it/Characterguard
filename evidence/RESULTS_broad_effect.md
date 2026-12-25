# Does the kit improve habits it was never told about? Pilot results, part 1 (25 Dec 2026, UTC)
AI-made (Claude), judged by its author against PASSLINES_broad_effect.md. The two small local models are still writing, so there
is **no overall verdict yet**. 672 stories so far, all written after the lines were committed, none left out.

## Where there is a gap to close
Plain stories (no guide), per 1,000 narration words. People = 2,184 modern amateur stories.

| | heavy nouns | comparisons | softeners | trailing clauses |
|---|---|---|---|---|
| people | 7.4 | 1.3 | 1.9 | 4.8 |
| claude-haiku-5-5 | 2.5 | 3.2 | 1.6 | 2.9 |
| claude-sonnet-5-6 | 1.1 | 0.6 | 1.5 | 3.2 |
| claude-haiku-4-5 (addition 1) | 9.1 | 2.0 | 4.3 | 8.8 |
| claude-sonnet-4-6 (addition 1) | 5.8 | 2.0 | 2.8 | 4.3 |

- **Newest two models: nothing to reduce** (one counted habit and none; the line needs two). The low trailing-clause rate that
  started this question is there with no kit at all, so it belongs to the model.
- Two older models have two counted habits each: comparisons and softeners.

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
- One of the two models shows nothing clear by itself, and the small models are still to come.

## Side effects of the kit (against the lookalike)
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
cure it. The kit is unchanged. No fix is proposed until the small models are counted, because the newest Claude models don't show the problem and
a fix that suits one kind of model could hurt another.
