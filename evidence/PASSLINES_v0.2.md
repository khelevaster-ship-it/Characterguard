# CharacterGuard v0.2: pass lines, written BEFORE any code change or run
AI-made (Claude), 2026-11-12 16:48 UTC.

Why: an outside AI review (16:46 UTC) found faults in v0.1. Confirmed by reading the code and by
running it: (1) with two judged characters, core.distances() standardises the two distances to -1 and +1 in each space,
so the gap is at most 2.00 and can never pass the 2.16 flag line; (2) --gate stops on any flag, and at 3.7% false alarms
per block nearly every real script would stop; (3) the readers turn "The narrator: enters quietly." into a speaker and
delete [bracketed] words without saying so; (4) one long speech becomes one oversized block.

## Step 0 (before any change)
Re-run v0.1's line 4 harness on freshly downloaded copies of the same 11 Gutenberg plays (scratch cg2/plays). It must give
the 9 Nov figures within rounding (threshold 2.16, false alarms 3.7%, planted caught 78.5%), or the copies differ and
that is reported before anything else.

## The changes (only these)
A. The gap is put on a scale that does not depend on cast size: in each space, the distances are divided by the spread
   of ALL block-to-voice distances in the script (computed in a first pass), not by the spread across the cast for that
   one block. The flag line is set again on the 7 calibration plays at their 95th percentile, exactly as in v0.1.
B. --gate stops only on a "strong" flag: a block above the 99.5th percentile of the calibration gaps. Every other flag is
   reported and does not stop the upload.
C. Readers say what they could not read cleanly: speakers seen only once or twice, lines with a second "Name:" inside,
   and how many words markup cleaning removed (with examples), in a "Check the reading" section at the top of the report.
D. A speech over 250 words is split at sentence ends into pieces of about 250 words, each keeping its line number.
E. Wording: "no training on your project", "closest measured voice in this cast", "at least 1,250 words", --gate's
   false-alarm odds stated in the README, and the one flag the bundled example raises is named in the README.

## Lines (each run once, after the code is frozen)
L1. Same as v0.1 line 4 on the 4 held-out plays, 5 seeds: false alarms at most 10%, planted blocks caught at least 50%.
    Reported beside v0.1's 3.7% and 78.5%.
L2. Two-character casts (new): from the 4 held-out plays, every pair of characters who each have 1,250+ words becomes its
    own script; in each of 5 seeds, one block of about 250 words of the other character's lines is planted under each
    name. Caught at least 50%, false alarms at most 10%. (v0.1 catches 0% here by construction.)
L3. The gate: on the 4 held-out plays with nothing planted, count the plays where --gate would stop; on the planted
    scripts of L1, the share of planted blocks that are strong flags. Reported only (4 plays is too few for a line),
    with the per-block strong-flag rate on real blocks, and the odds for a 30,000-word script computed from it.
L4. Reader checks: fixture tests that the narrator line, a two-speaker line and bracketed words each appear in "Check the
    reading", and that a 600-word speech becomes 2 or 3 blocks with its line number. All must pass.
L5. The bundled tests and v0.1's five-format check still pass.

## Honest limits, stated beforehand
- Planted drift is still another character's real lines, not a writer's slow drift; that test is not part of v0.2.
- Only AI made these tests; the plays are Gutenberg plays.

## Amendment 1 (2026-11-12 16:53 UTC, before calibration of the new score and before any L run)
Why: a second outside AI review (16:51 UTC) found that modern or generic lines put under a character are never
flagged: they are far from every voice, so their gap to the nearest other voice is small or negative. Reproduced on the
v0.2 code at that point: 4, 8 and 16 hand-written modern speeches under Charles in the example raised no flag (scratch
cg2/drift/probe.py). The review also found readers dropping 'ORLA (whispering): text' and Ink choice lines '* [Yes] JOE: text'.

Added changes:
F. A second score, "unlike anyone in this cast": how far a block is from its own leave-one-out voice, against the median
   and spread (MAD) of that distance over every block in the script. A block flags if the gap passes THRESHOLD or this
   score passes SELF. Then one re-estimate: blocks above SELF are kept out of every leave-one-out voice and all blocks are
   scored again, so a run of drifted blocks does not become the voice it is judged against.
   Calibration on the 7 calibration plays only: THRESHOLD stays the 95th percentile of the gap (1.82, already set);
   SELF = 97.5th percentile of the new score; SELF_STRONG = 99.5th percentile. Set once, before L1.
G. Readers: 'NAME (direction): text' is read as NAME; an Ink choice's leading [..] before 'NAME:' is taken off;
   speaker labels such as Narrator, Direction, Stage, Action, Description, Note are listed in "Check the reading".
H. Reasons keep their numbers (per 1,000 words, this block vs the character); the sample lines come from the
   character's most typical blocks (lowest distance to their own voice), so drifted lines are not quoted as the voice.

Added lines (run once each, after the code is frozen):
L1 and L2 now count a flag from either score. Same limits (false alarms at most 10%, caught at least 50%).
L6. Out-of-cast drift: on the 4 held-out plays, 5 seeds, under each judged character one block of about 250 words of a
    character from a DIFFERENT held-out play (another author and period) is planted. Caught at least 50%, false
    alarms at most 10%.
L7. Drift that runs on: as L6 but three consecutive out-of-cast blocks (about 750 words) under each name. Share of those
    blocks flagged at least 50% (reported with the share from the same run without the re-estimate).
L8. The reviewer's probe: 8 and 16 hand-written modern speeches (cg2/drift/modern.py, written by Claude, not real
    writing) under Charles in the bundled example. Reported only: flagged or not, and where.
Limit added: out-of-cast drift here is other old plays and Claude-written modern lines, not a real writer's or AI's drift.

## Amendment 2 (2026-11-12 16:56 UTC, before any L run; replaces how F measures, and the SELF calibration done under amendment 1)
While writing the unit tests (fixtures only: Claude-written router-manual sentences put under Charles in the bundled
example; not an L line), the amendment 1 score still missed drift that runs for several blocks: with 9 such paragraphs
(about 800 words) the leave-one-out voice already held the other drifted blocks, so they scored as Charles's MOST typical
blocks. This is the reviewer's "the voice model absorbs the drift" point, confirmed.
F now: "unlike anyone" = the MEDIAN distance from a block to each of the character's OTHER blocks (block to block, both
spaces, each space divided by the spread of all block-to-block distances in the script), put against the median and MAD
of that over every block in the script. The median means drift under half of a character's lines cannot become the
yardstick. The one re-estimate stays (blocks above SELF are kept out of the voices the gap is measured against).
SELF and SELF_STRONG are calibrated again by the same rule (97.5th and 99.5th percentiles, 7 calibration plays only).
The amendment 1 values (1.69, 2.06) are void. Fixture check before calibration: router paragraphs x3 scored 3.16; x9 scored
2.37, 3.33, 3.27; the clean example's highest real Charles block 2.97 (row 363, the block already flagged by the gap).

## Amendment 3 (2026-11-12 16:59 UTC, before any L run): code frozen
- The one re-estimate is removed: breaking it on purpose changed no test, and the median score already keeps a run of
  drifted blocks from becoming the yardstick. SELF calibration ran without it, so 1.80 / 2.25 stand.
- "Most typical blocks" for the sample lines = the lowest "unlike anyone" scores (the leave-one-out distance picked
  drifted blocks as typical in a fixture).
- Found, not fixed: a character's last few lines under 150 words that do not fill a block are not checked (as in v0.1).
- Unit tests: 13 pass. Each new test was broken on purpose (scratch cg2/brk/breaks*.txt). One weak spot: with the
  sampler's preference removed the sample test still passes on this fixture by luck of spacing; it does fail when the
  preference uses the wrong yardstick.
Frozen code fingerprint (sha256 of characterguard/*.py, first 16): 1ca35ed4d9eaf4d5. Constants: THRESHOLD 1.82, STRONG 3.02, SELF 1.80,
SELF_STRONG 2.25. L1, L2, L3, L6, L7, L8 now run once each.

## Note after the runs (2026-11-12 17:05 UTC; nothing re-run, nothing tuned)
L3's "per-block strong rate" was pre-registered from the planted scripts. Those give 0.1% (2+0 of 2,707 real blocks),
but planting another play's lines widens the script's spread and so shrinks every real block's score: that rate is
biased low. The unplanted held-out plays give 5 strong of 284 blocks (1.8%), and the gate would stop 2 of the 4 plays.
Both are reported; the unplanted figure is the one to quote.
