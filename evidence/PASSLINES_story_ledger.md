# Story ledger and the first kind of agreement: pass lines (26 Dec 2026, written before any code or run)
AI-made (Claude). Steps E1 and E2 of the [roadmap](../ROADMAP.md). No AI model takes part in either step.

**The test world.** A headless village simulation from a separate project: people are born, eat, get hurt, pair off, die, and choose what to do with their own minds, in whole numbers from a seed. One band is
followed person by person. Its food, land and winters are stand-ins, and its minds are an older version than the newest one, so results speak for this test world only. The link between it and
the ledger is not in this repository. The ledger is, and knows nothing about villages.

**Two sets of worlds.** Seeds 1 to 60 are for building and for setting the rule's numbers. Seeds **1001 to 2000** are for the count and are not run before the code and every number
are frozen in a commit. A mark is never moved after a counted run has been seen. If a run shows a mark was badly chosen, it stays failed and the next version gets a new one.

## E1, the ledger (1,000 worlds, 50 years each, no god acting)

| # | Must hold | Passes when |
|---|---|---|
| L1 | Same seed, same record | Two builds (gcc and clang) with different numbers of worlds at once give the same ledger fingerprint in all 1,000 |
| L2 | It only reads | The world's own fingerprint at year 50 is the same with the ledger on and off in all 1,000 |
| L3 | Nobody knows what they couldn't have learned | 0 cases. Counted by a separate program in another language, from the raw record: whoever saw it was alive and in that place at that time; whoever was told was in the same place as a teller who already knew |
| L4 | Causes come first and are connected | 0 causes that are later than what they caused, missing, or share nobody and nothing with it. Same separate program |
| L5 | Agreements close once | 0 agreements closed twice, reopened, or left standing with a dead party for more than a day |
| L6 | The checks can fail | Each of 10 faults planted on purpose is caught: a witness who wasn't there; a teller who didn't know; someone told after death; a cause after its effect; an unconnected cause; an agreement closed twice; one left open with a dead party; the ledger nudging the world; a record that depends on what else is running; an event dropped while someone alive still knows it |
| L7 | Small and quick | Over the 1,000 worlds: no more than 10% slower in total, and no world's kept record over 1 MB at year 50 |

## E2, agreements: sharing food until something the world can check

A hungry person (or a hungry child's carer) may ask someone who eats better. The other person's own nature, their own hunger and what they know about the asker decide yes or no. The ending comes from why the
asker is short: until they are well, until the winter is over, until the band has enough again. Everything goes in as a proposal, through the same door a generator would use.

Three runs of the same 1,000 worlds: agreements off, agreements on, and agreements on with a caring god.

| # | Must hold | Passes when |
|---|---|---|
| P1 | No food made or lost | 0 meals where what was eaten differs from what was dealt, with agreements on |
| P2 | An agreement changes who eats | Up to one agreement from each of the first 400 worlds that have one, picked by seed. The world is run again with that pair unable to agree. The person it was for is hungrier over the next 30 days in at least **80%**. As a control, a different pair in the same world is blocked instead: no more than **20%** change for that person |
| P3 | Neither always nor never | Of people who go short 5 days or more, between **10% and 90%** ever get an agreement, and between **10% and 90%** of asks are refused |
| P4 | They end in different ways | No single ending is over **70%** of all endings, and at least 4 endings are each **3%** or more (kept to its end, broken, a death, no longer possible) |
| P5 | The letter and the need can part | With the caring god, at least **5%** of agreements end because the god's act met the wording while the person still went short in the next 7 days |
| P6 | It doesn't wreck the village | People alive at year 50, on against off: the total differs by no more than **5%**, and no more than **1%** more worlds end with nobody |
| P7 | A broken word is remembered | People who know someone broke an agreement say yes to them less often than people who don't know, by at least **10 points**. Nobody who doesn't know acts as if they did: 0 cases |

## The open door (200 worlds)

The larger aim needs a generator to be able to propose things nobody planned. A stand-in throws random agreements at the world: parties, duties, amounts and endings drawn at random from the world's word list, a third
of them nonsense on purpose (dead people, unknown words, food below zero, endings already true).

| # | Must hold | Passes when |
|---|---|---|
| D1 | The world has the last word | 0 invalid agreements accepted, by the separate program. Every refusal has a reason. No crash |
| D2 | Combinations nobody planned can happen | At least **20** agreements of a shape the built-in rule never makes (more than two parties, duties running both ways, two or more endings, or a different duty) are accepted and carried out, with no change to the ledger's code |
| D3 | Replay without the proposer | With the rule and the random stand-in both switched off, and only the recorded proposals read back, all 200 worlds end the same: same world, same ledger |
| D4 | Nothing unknown is lost | A saved ledger holding words this build doesn't know loads and saves again unchanged |

## What this can't show

- Whether any of it makes a good story. For that, **ten people-sized stories are picked at random by a fixed rule** from the counted worlds, five with agreements and five without, and read by a person
  who is told only that some worlds had agreements and some didn't. No pass line: it is one reader.
- Whether it carries over to newer minds, real land and food, or a game someone is playing.
- Whether a real AI model's proposals would be any good. The random stand-in tests the door, not the ideas.

## If it fails

The failure is written up as it stands. E1 failing on L1 to L5 stops the work until fixed, and the fix is counted on fresh seeds (2001 to 3000). E2 failing P2 or P6 means the rule is wrong, and it stays out of any game.

## Frozen before the count (26 Dec 2026, added after practice on seeds 1 to 60 only)

No mark above has been changed. The ledger's code is the commit that adds this section. The link to the test world, the separate checker and the paired-run scripts aren't in this repository; together their
SHA-256 is `453bb628ad183f079df7cb8163bdf04ceaa5b32cbdcb7a18e387f1c247ac7176`.

**The rule's numbers.** Short means a day's hunger of 6,000 or more out of 10,000 (the test world's own line for "weak"), and it is news after 5 days running. A person asks at most once in 30 days. They ask for 3
units a meal out of 12. Nobody owes more than 6 units a meal. The chance of going back on it is at most 0.6% a meal, for the hungriest and least honest. The band's hungry time begins under 70% food a head and is
over above 74%. The ending is the first of these that fits why they are short: they are ill or hurt (until well), an orphan (until grown), a hungry time (until there is enough), winter (until it is over),
otherwise 30 days.

**What the paired runs block.** The chosen pair's asks are answered as a no would be: the asker loses that month's ask. A harder version, where the asker turns to someone else at once, is run and reported beside
it without a mark.

**What I already expect from practice.** P4 will probably fail: about 80% of agreements are kept to their end and 18% broken, and deaths and partings are near 1% each, because most agreements last one winter. P5 will
probably fail too, at about half its mark. They stay as they are.

**How the ten stories are picked.** For story *i* (1 to 10) take the SHA-256 of "story *i*" as a number. Its remainder by 1,000, plus 1001, is the seed. Odd stories have agreements on, even ones off. The start is a
day in years 5 to 45, from the same number divided by 1,000. The person is drawn, by the next digits, from everyone aged 14 or over in the village that day. The story is what that person took part in over the
next three years, with what directly caused it, at most 15 lines, the weightiest kept. Fewer than 6 lines: the next person in the same draw. No story is dropped for being dull.

**A change to how the ten stories are picked (26 Dec 2026, made on practice worlds, before any counted world was opened for a story).** Trying the rule above on twelve practice worlds showed three gaps, so:
an agreement and what came of it are one line, and so is everybody who sat with the same person for the same trouble. The person is drawn from everyone aged 18 or over, not 14. If nobody in the village has
six lines in those three years, the one with the most is used, and the story stays short. The writer's SHA-256 is `190655d58c1a477c1ba07e276f11781de3b5ed45d60d44b920ea01700dce18f9`. The lines are put together by fixed code from the record, with made-up names. No AI
writes, picks or orders them.

## Second freeze (26 Dec 2026): the first version was stopped before it was counted

The ten stories were drawn from the first version while its long run was still going, and reading them showed two faults no mark had caught. The run was stopped after about 100 of the 1,000 worlds, nothing from
it was counted, and those ten stories are kept. (The note above about how stories are picked was written before the draw. Its commit landed a few minutes after it, because the first attempt to commit was refused.)

- **A father wouldn't feed one hungry child because another of his was hungry**, so both went without. Now, when someone is asked to feed their own child, another hungry child of theirs isn't a reason to refuse.
- **People asked the same person dozens of times after being told no.** Part of this was in the ledger: a full mind dropped "she told me no" to make room for heavier news about other people. Now what happened to
  you outweighs news by 30 points when a full mind has to drop something. And nobody asks a person who has told them no twice within a year. In the stories, the same refusal repeated is one line with a count.

**No mark is changed.** Because ten of the worlds from 1001 to 2000 have been read, everything is now counted on seeds **2001 to 3000**, the paired runs on the first 400 of those with an agreement, the open-door
runs on the first 200, and the ten stories are drawn again from "second story 1" to "second story 10" with 2001 as the first seed. The ledger's code is the commit that adds this section. The link, the checker, the paired-run scripts and the story writer together have the SHA-256 `3e172d81a9702dd5b2ab855b513cc49a04caab1671eccbcb6ec57d5ff42f21e6`.

**What I now expect to fail, from 16 practice worlds:** P3's first half (92% of people who go short get an agreement at some point in their lives, and the mark is 90%), P4 (84% of agreements are kept to their
end) and P5. The mended rule makes P3 and P4 worse, not better. They stay as they are.

## Third freeze (26 Dec 2026): the second mend didn't work, and now a check watches it

The note above says nobody asks a person who has told them no twice within a year. That was wrong. In the second set of ten stories, one woman asked the same neighbour 34 times in three years: a very busy mind still
lost the refusals. That count was stopped in its first minutes, and nothing from it was counted.

- A person now keeps being told no as their own memory for a year, apart from news.
- The separate checker now tests what the rule says of itself: never the same request twice within 30 days, never a third time in a year after two refusals, and never "another child of mine is hungry" as a reason
  not to feed your own. It finds both faults in the earlier versions (2,048 third requests in one practice world) and none in 26 practice worlds of this one.

**No mark is changed.** Everything is counted on seeds **3001 to 4000**. The ten stories are "third story 1" to "third story 10", with 3001 as the first seed. The first two sets are kept, faults and all. The ledger's
code is the same as at the second freeze. The link, checker, paired-run scripts and story writer together have the SHA-256 `6b537c47197fd082269f498cd82b1a2a0e557ebb6481a2bae70d6e3d737132da`.

**What I now expect to fail:** P3's first half (96% of people who go short get an agreement at some point, and the mark is 90%), P4 (82% kept) and P5.
