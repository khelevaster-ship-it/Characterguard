# Story ledger and the first kind of agreement: results (counted 26 Dec 2026)
AI-made (Claude). Marks and rules: `PASSLINES_story_ledger.md`, frozen in commit a496c6f before any counted world was run. 1,000 worlds, seeds 3001 to 4000, 50 years each. No AI model takes part.

**The ledger passed all 7 of its marks. The food agreement passed 4 of 7. The open door passed all 4.** No mark was changed.

## E1, the ledger

| # | Mark | Result | |
|---|---|---|---|
| L1 | Same seed, same record on two compilers | 1,000 of 1,000 the same | Passed |
| L2 | It only reads | The world is the same with the ledger on and off in 1,000 of 1,000 | Passed |
| L3 | Nobody knows what they couldn't have learned | 0 cases in 90,153,625 things known | Passed |
| L4 | Causes come first and are connected | 0 faults in 3,050,605 causes | Passed |
| L5 | Agreements close once | 0 faults in 588,157 that closed | Passed |
| L6 | The checks can fail | 10 of 10 planted faults caught | Passed |
| L7 | Small and quick | 7.6% slower in total. The largest record is 324,003 bytes, or 337,914 with agreements on | Passed |

The numbers for L3 to L5 are from the run with agreements on. The run without them and the run with a caring god were checked too, and had none either.

*L6, one thing to know.* On the fault that puts a cause after its effect, the checker reported 14 cases and then stopped with an error on one world, because the cause it went to look up didn't exist. The fault is caught either way, but a checker should report and carry on.
The newer checkers used for `PASSLINES_wants.md` and `PASSLINES_lives.md` were run on their own planted faults without stopping.

## E2, sharing food

| # | Mark | Result | |
|---|---|---|---|
| P1 | No food made or lost | 0 of 14,124,014 meals | Passed |
| P2 | An agreement changes who eats | With their agreement blocked, the person was hungrier in 99.2% of 400 worlds (mark: 80%). With somebody else's blocked, anything changed for them in 2.2% of 230 (mark: no more than 20%) | Passed |
| P3 | Neither always nor never (10% to 90%) | 40.5% of asks were refused. **95.6% of people who ever went short got an agreement at some point** | **Failed** |
| P4 | They end in different ways | Kept to the end **82.4%** (mark: none over 70%), broken 15.5%, a death **1.2%**, no longer possible **0.9%** (mark: 3% each) | **Failed** |
| P5 | The letter and the need can part (at least 5%) **1.8%** (11,651 of 653,907 that ended, in 1,000 more runs with a caring god). The god's act ended 4.8% of them, and in 37% of those the person still went short within the week | **Failed** |
| P6 | It doesn't wreck the village (within 5%) | 55,038 people alive at year 50 against 54,278: 1.4% more. 1 empty world in each | Passed |
| P7 | A broken word is remembered (at least 10 points) | People say yes 39.7% of the time to somebody they know broke one, and 63.6% to somebody they don't: 23.9 points. 0 cases of acting on what they didn't know | Passed |

**The harder version of P2**, reported without a mark: when the person turns to somebody else at once, only 40.0% were hungrier. Another person usually helps.

**What the failures mean**

- *P3.* In fifty years nearly everybody who goes hungry finds somebody to say yes once. The mark counted a whole life, and that was too long a stretch to tell people apart.
- *P4.* Most agreements here last one winter, so there is little time for a death or a parting to cut one short. That was expected and written down before the count.
- *P5.* When a god feeds or heals somebody, it usually does solve the trouble. The gap between the wording and the need is real but rare here. Endings with more room for it, such as "until you can hunt again", need things this test world doesn't have.
The rule is still allowed to go on under the frozen plan, because P2 and P6 passed. It hasn't been put into any game.

## The open door

200 worlds, with a stand-in throwing random agreements at them all the time: 1,200,000 proposals.

| # | Mark | Result | |
|---|---|---|---|
| D1 | The world has the last word | 0 invalid agreements accepted. 1,072,636 were turned away as not possible and 43,973 were refused by the person asked. Every refusal has a reason. No crash | Passed |
| D2 | Combinations nobody planned can happen (at least 20) | **29,443** agreements of a shape the built-in rule never makes were accepted and carried out at least once: 13,021 between three or more people, 13,301 with duties running both ways, 15,510 with several endings, 11,635 about something other than food. The ledger's code didn't change | Passed |
| D3 | Replay without the proposer | 200 of 200 worlds end the same from the recorded proposals alone | Passed |
| D4 | Nothing unknown is lost | 200 of 200 saved records were loaded by a fresh ledger that had never seen any of their words, and saved again unchanged | Passed |

This is the part the larger aim needs most. Something outside the world can propose what nobody planned, the world decides what is possible, and the same record comes back without the proposer.

## Read by a person

Ten records were drawn by the fixed rule and read by one person, who wasn't told which had agreements. His answer: "These aren't stories, they're just check marks of when they have kids." The two he called "far more interesting" both had asking, refusing and a broken
promise in them. That is why the next parts follow one want from its beginning to its end (`PASSLINES_wants.md`, `PASSLINES_lives.md`).

## What it doesn't show

Whether it carries over to newer minds, to real land and food, or to a game somebody is playing. The random stand-in shows that the door works. It says nothing about whether a real model's ideas would be any good.
