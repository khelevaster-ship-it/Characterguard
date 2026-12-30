# More than food: pass lines (26 Dec 2026, written before the counted runs)
AI-made (Claude). The third part of step E2 on the [roadmap](../ROADMAP.md). No AI model takes part.

**Why this exists.** Five followed wants were shown to the same reader as before. He found them "certainly a lot more interesting, but why is it only about food?" The answer was that food was the only promise built. Asked who he would go
back to, he named a man who had left to start a new camp, and the test world had stopped following that man the day he left. So this part does two things: people now want more than food, and people who leave stay in view.

**What was added.** Six wants in the test world, each made only of what people there could already do (court, leave together, learn beside somebody who knows, sit with the sick). The ledger itself did **not** change (decision 14).

| Want | Begins when | Ends when |
|---|---|---|
| Win somebody | The world's own courting rules say they are drawn to them. Nobody under 18 | They become a couple, one of them pairs with somebody else, it comes to nothing, they are turned away because of a grudge or a broken promise, or one of them is gone |
| Start a camp | Their camp is too full or hungry, they were shunned, or they lost the one they wanted | They leave, together with everyone who said yes; somebody grown in their own home won't come; too few will; or two years pass |
| Make the new camp last | The first evening there | Three years on it is as big as when they came, or smaller; or it is as good as empty |
| Learn a craft | Only one or two in the camp know it | They have learned it, they gave up after two noes, or three years pass |
| Pass a craft on | They are one of the one or two who know it, and are getting old or are ill | Somebody else in the camp has learned it from them, or they gave up after three noes |
| See somebody through | Someone close to them takes a bad turn, and they know it | That person gets well, or dies |

Four new things people can promise each other: to stand aside for a rival, to come along, to teach, and to sit with someone ill. Each can be refused for a reason that must be true, and each can be broken. Broken ones start the same grudges
and debts as a broken promise about food. Nobody is made to leave: everybody grown has to say yes for themselves, and a home goes together or not at all.

**Everyone stays in sight.** In the earlier tests a camp that split off was reduced to a head count. Here every camp is run in full. That is only good enough for a test (decision 15).

**Worlds.** Seeds 1 to 60 are for building and for setting numbers. Seeds **5001 to 5200** are for the count, 50 years each, and are not run before the code and every number are frozen in a commit. A mark is never moved after a counted run has been seen.

| # | Must hold | Passes when |
|---|---|---|
| N1 | Same seed, same record | gcc and clang, with different numbers of worlds at once, give the same world and the same ledger in all 200 |
| N2 | It can be switched off | With the new wants off, seeds 5001 to 5100 give the same world and the same ledger as the version frozen for `PASSLINES_wants.md`, in all 100 |
| N3 | Every want, refusal and promise is real | 0 findings by the separate checker. Beyond everything it checked before: nobody under 18 courts; a home never splits; nobody goes along without having said yes; nobody learns from someone outside their home who didn't promise to teach; every new reason for a no is true; every new ending happened; nobody is counted as gone without having died |
| N4 | No food made or lost | 0 meals where what was eaten differs from what was dealt |
| N5 | They don't all end the same way | Win somebody, and start a camp: no ending over **80%**, and at least 3 endings of **5%** or more. Learn a craft: no ending over **80%**, and at least 2 of **10%** or more |
| N6 | It isn't only about food | In at least **90%** of the worlds all four new subjects (love, leaving, knowing, sickness) come up, and wants of these four are at least **10%** of all wants begun |
| N7 | One kind leads to another | Of the wants about love, leaving, knowing or sickness that met trouble, between **5%** and **60%** leave somebody wanting something of a different kind |
| N8 | What they do matters | With sitting beside the sick switched to make no difference (seeds 5001 to 5060), people somebody tried to see through die at least **2 times** as often as when it does |
| N9 | It doesn't wreck the villages | People alive at year 50 in all camps, against the plain rule in worlds where nobody pairs before 18 either: the total differs by no more than **10%**, and no more than **1%** more worlds end with nobody |
| N10 | Small | The kept record at year 50 is no more than **10,000 bytes** for each living person, in every world |
| N11 | The checker can fail | 14 new faults planted one at a time in a clean record are each caught, and the untouched record passes |

**What is shown to a reader.** Five followed wants, **one of each kind**: leaving, love, knowing, sickness and food. Each is drawn by a fixed rule from the first 60 counted worlds: the word "mix" and the kind, hashed, picks one from every want of that
kind that met a refusal, a broken promise or a closed door, is over, and left somebody wanting something new. Each is followed through to the wants it led to, at most five. Plain code picks and words them. None is dropped or swapped after reading.
The reader is told how they were picked, and what they are for. No pass line: it is one reader.

**What this can't show.** Whether these make good stories to people who weren't told where they came from, or whether they stay interesting for long. The kinds were chosen by hand. Owning things and theft, leaders, violence and fights over land are still missing, because the
test world has none of them.

## Frozen (26 Dec 2026, after practice on seeds 1 to 48 only)

- The ledger is unchanged since `PASSLINES_story_ledger.md`. The link, the checker, the program that follows wants and words them, the drawing rule and the scoring, together with the ledger, have the SHA-256
  `b383a219ee54045a104c565275d2f1581f924053a024359f5722211132b7277f`.
- Eight kinds of fault were found by the checker and mended before the freeze. A family set out the evening their baby was born and left without it. Parents forgot the same night that their own child was ill, because their minds were
  full. Endings were given for reasons nobody remembered. The rest were smaller.
- N11 was run before the count, on two practice worlds: 14 of 14 planted faults caught in each, and both untouched records passed.
- What practice showed, so the count can be compared with it (48 worlds, before the last two mends): new wants were 14.6% of all, 9.7% of those that met trouble led to another kind, and the largest record took 7,077 bytes for each living
  person. In 12 worlds of the final version, 4.8% of the sick that somebody tried to see through died, against 24.2% when sitting with them made no difference, and the largest record took 7,275 bytes.
- **Fewer people.** In practice there were 6.4% fewer people alive at year 50 than under the plain rule with the same age rule, and 16.3% fewer than in the test world as it was, where people pair from 16. The mark is set against the first.
  The second is a cost of this version, and it is reported with the result.
- Expected to be one-sided, so no mark is set: seeing somebody through (about 95% get well), a new camp lasting (about 92% do), and passing a craft on (about 87%).
- The paying-back fault listed in `RESULTS_wants.md` is mended here: food given to someone you owe settles it, whoever asked. With the new wants off, the old version is kept exactly, fault and all, so N2 can be checked.
