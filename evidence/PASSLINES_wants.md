# Wants that last: pass lines (26 Dec 2026, written before the counted runs)
AI-made (Claude). The second half of step E2 on the [roadmap](../ROADMAP.md), and the ground for E3. No AI model takes part.

**Why this exists.** The first ten records drawn from the ledger were read by one person, who found most of them "just seem like a calendar". The two that held his interest were the two where somebody needed
something, was refused or let down, and it changed what came after. So the people in the test world now go after things.

**What was added.** A **want** in the ledger (decision 12): who, what, about whom, what brought it on, and the endings the world can check. In the test world there are four, each made only of what
people there could already do (share food, ask, refuse, keep quiet, tell, go without):

| Want | Begins when | Ends when |
|---|---|---|
| Get someone fed (or oneself) | They have gone five days short, and the one who looks after them knows it | Somebody helped, the hungry time passed, they went without until it passed, or one of them is gone |
| Win back someone's trust | They broke a promise to them, and are the sort who minds | They kept a later promise to them, gave up after three noes, let it go in three years, or one of them is gone |
| Make someone answer for it | That person broke a promise to them, held a secret over them, or said no not long before somebody died | Forgiven after a promise kept, turned away hungry in their turn, let go in three years, or one of them is gone |
| Pay someone back | That person kept a promise that mattered, and isn't family | They fed one of theirs in turn, let it go in ten years, or one of them is gone |

The world can say no to a want, and so can the person whose want it would be. A want makes nobody act. The test world and its limits are those in `PASSLINES_story_ledger.md`.

**Worlds.** Seeds 1 to 60 are for building and for setting numbers. Seeds **4001 to 4300** are for the count, 50 years each, and are not run before the code and every number are frozen in a commit. The same
rule as before: a mark is never moved after a counted run has been seen.

| # | Must hold | Passes when |
|---|---|---|
| W1 | Same seed, same record | gcc and clang, with different numbers of worlds at once, give the same world and the same ledger in all 300 |
| W2 | It can be switched off | With wants off, seeds 4001 to 4100 give the same world and the same ledger as the version frozen before wants existed, in all 100 |
| W3 | Every want has a real reason, and ends only in a way that happened | 0 cases, by the separate checker, of: a want whose cause its owner didn't know, or that isn't a reason for it; the same want twice; an ending that didn't happen; a refusal for a grudge nobody held, for hunger when it wasn't their food, or for anything else the record shows to be untrue; a "secret" ten people knew; someone asked a third time in a year |
| W4 | No food made or lost | 0 meals where what was eaten differs from what was dealt |
| W5 | They don't all end the same way | For each of the three wants about another person: no ending over **80%**, and at least 3 endings of **5%** or more |
| W6 | One thing leads to another | Of the wants to get someone fed that met a refusal or a broken promise, between **5% and 50%** leave somebody wanting something new about somebody else |
| W7 | A grudge is felt | People somebody holds something against are refused at least **15 points** more often than others |
| W8 | It doesn't wreck the village | People alive at year 50, wants on against the plain rule: the total differs by no more than **5%**, and no more than **1%** more worlds end with nobody |
| W9 | Small | No world's kept record over 1 MB at year 50 |
| W10 | The checker can fail | 10 faults planted one at a time in a clean record are each caught, by the test meant for them, and the untouched record passes |

**What is shown to a reader.** Five wants from the first 60 counted worlds, drawn by a fixed rule: the word "want" and a number, hashed, picks one from every want to get someone fed that met a refusal or a broken promise, is over,
and left somebody wanting something new. Each is followed through to the wants it led to, at most five. Plain code picks and words them. None is dropped or swapped after reading. The reader is told how they were picked. No pass line: it is one reader.

**What this can't show.** Whether these make good stories, whether people who weren't told would choose them over random records (that is E3's own test), or whether four wants stay interesting for long. The four were chosen by hand; the
ledger doesn't know them, and a fifth needs no change to it.

## Frozen (26 Dec 2026)

- The ledger is as committed with this file. The link, the checker, the program that follows wants and the ledger together have the SHA-256 `28b85fde179ed97a6435404dca34084d3dda4a3165d7b56b08e0374a919550b5`.
- On the 60 practice worlds the checker found nothing, after six faults it or a reading had shown were mended: wants with no reason written down; minds so full of strangers' deaths that nobody remembered a broken promise; a "secret"
  the whole camp had seen; people refusing to shun somebody "because their own child was hungry"; repaying a debt starting a new one, back and forth; and a want whose ending lost the event that settled it.
- W10 was run before the count, on two practice worlds: 10 of 10 planted faults caught in each, and both untouched records passed.
- **Expected to fail:** W5 for "make someone answer for it". In practice 59% are let go and 30% forgiven, and no third ending reaches 5%. The mark stays.
- The first version's own marks and counts (`PASSLINES_story_ledger.md`) are untouched. They are counted on the version before wants.
- **Changed after the freeze, before any counted want was drawn or read:** the wording of the followed wants, not which ones are picked. It now gives a child's age and, at the end, what became of everyone it was about.
  The program that words them has the SHA-256 `253984f4af46e0eb5fbd8bdd4f0a747b8fcf3101e719b57b8eea03d885cc8ccf`. The one that lists and counts is still the first.
