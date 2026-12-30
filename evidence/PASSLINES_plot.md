# Noticing a plot: pass lines (29 Dec 2026, written before the counted worlds were looked at)
AI-made (Claude). The first part of step E3 on the [roadmap](../ROADMAP.md). No AI model takes part.

**Why this exists.** Five followed wants, one of each kind, were shown to the same reader as before. The one he liked best was about learning a craft, "because it shows a little bit more. It shows that somebody had a desire to do something, they tried to do it,
and they had to overcome obstacles to be able to succeed, and then they succeeded". And: "the subject matter of the story matters less than the actual story. It has to have a plot that we can follow. That's what turns these into little people instead of just a calendar." So the
first thing to notice is that shape, whatever it is about.

**The rule.** A want that is over has a plot when all three hold:

1. It ended the way the person wanted.
2. Somebody else stood in the way: they said no to something the person asked for it, or broke a promise to them, or the one the want is about wouldn't see them.
3. After the last of those, the person did something more toward it that wasn't refused: asked and got a yes, came courting, gave or helped, or sat beside somebody ill. Where the record says what brought the ending about, that has to be among it.

An event counts only when the record traces it back to the want. The rule never looks at what the want is about.

**A gap, known now.** For five kinds (win somebody, start a camp, see somebody through, make a camp last, make somebody answer) the test world doesn't write down which try brought the ending about. For those, only the order of things counts.

**Worlds.** Seeds 5001 to 5060, already counted for `RESULTS_lives.md`, were used to build the rule. Seeds **6001 to 6048** are the count, 50 years each, with the test world exactly as frozen for `PASSLINES_lives.md`. They were run while the rule was being written, and nothing in
them was opened before this file was committed.

| # | Must hold | Passes when |
|---|---|---|
| S1 | The rule does what it says | A second program, written separately in another language from the words above, gives the same answer for every want that is over: 0 disagreements |
| S2 | Neither rare nor everything | At least one plot that isn't about food in **90%** of the worlds, and no more than **25%** of all wants that are over have a plot |
| S3 | A reader picks the ones it noticed | Eight pairs of short stories, blind. The reader says which one has a plot they can follow. They pick the rule's in at least **7 of 8** (guessing would do that 1 time in 28). "Neither" and "both" count against the rule |

**How the pairs are made.** One pair for each of eight kinds: start a camp, learn a craft, win somebody, pay somebody back, see somebody through, win back trust, pass a craft on, get somebody fed. Making a camp last and making somebody answer are left out, because they had only 7 and 13 plots in 60 worlds.
In each pair both are the same kind. One is drawn by a fixed rule from the wants with a plot. The other is drawn from the wants where somebody also stood in the way but the rule says there is no plot, the first in the draw whose length is within a quarter of the first one's. Each is told by itself, by the same plain code,
in the same wording. Which side comes first is drawn too. None is dropped or swapped after reading.

**What this can't show.** The rule was built from what this reader said, so S3 tests whether it caught what he meant. It doesn't show that other people like the same thing. Most of the others in the pairs fail or get there by luck, so it can't tell "a plot" apart from "a happy ending". A good story can end badly, and this rule
doesn't look for those yet. It also looks back over a finished record. Noticing a story while it is still going comes after this.

**Practice (60 worlds).** The second program found one fault in the first: a person refusing to see somebody else was counted as standing in their own way. It is mended, and the two now agree on all 172,534. 13.0% have a plot, nearly all of them about food, and every world had at least one that wasn't.

**Frozen.** The rule, the second program, the drawing of the pairs and the wording together have the SHA-256 `143c64551948904437c2877e39f79b75c83b8ea742711a011156de85197a5f15`. The word the draw uses is "plot test".
