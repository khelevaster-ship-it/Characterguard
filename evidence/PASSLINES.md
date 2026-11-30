# CharacterGuard v0.2.1: pass lines, written BEFORE any code change or run
AI-made (Claude), 2026-11-12 21:48 UTC.

Why: a third outside AI review (Grok, 21:48 UTC) of v0.2 found no serious bug and listed small
faults. Changes (only these):
R1. Screenplay layout: a line under a speaker that is only a bracketed direction "(whispering)" is listed in "Check the
    reading first" (not dropped silently); a line that starts with a bracket and has words after it keeps those words.
R2. When fewer than two characters have enough lines, the report still lists every character "not checked yet".
R3. The reader keeps what it removed per call (no shared module list), so two reads never mix their notes.
R4. The report shows the 3 most surprising reasons (as now); the .json copy keeps the top 6.
R5. --gate stops only when strong flags are dense: more than G strong flags per 100 checked blocks. G is set ONCE on the
    7 calibration plays: the highest strong-flag density among them, rounded up to the next 0.5. With no strong flag it
    never stops. The single-flag rule of v0.2 is gone.
Not changed: the detection scores and all four thresholds (1.82, 3.02, 1.80, 2.25). So L1, L2, L6, L7, L8 of v0.2 stand.

Lines (each run once, after the code is frozen):
G1. The 4 held-out plays, nothing planted: the gate stops at most 1 of 4 (v0.2 stopped 2 of 4).
G2. Reported only: the share of the bundled example and of the L1-style planted scripts (4 held-out plays x 5 seeds,
    another character's block under each judged character) on which the gate stops.
U1. Unit tests for R1-R5, each broken on purpose and seen to fail; all earlier tests still pass.
Limits: 4 clean plays is very few for a gate rate; the gate rule is still only checked on Gutenberg plays.

## Amendment 1 (2026-11-12 21:49 UTC, before any code change or run): a fourth review (a fresh Claude session, 21:48 UTC) is folded in
That review tested the readers and the gate harder and argued, rightly, that 4 clean plays are too few to set a
"strong flags per 100 blocks" line. Changes now (replacing R1-R5 above):
R1. Readers list EVERY non-blank line they did not read as dialogue, by reason, in "Check the reading first": no speaker
    (narration, Ink prose, a blank CSV speaker), a Yarn option without a speaker, a bracket-only direction, a screenplay
    transition (CUT TO: and similar all-caps lines ending in ':' are skipped, not read as dialogue). Names may start with
    an accented letter. A Yarn option '-> Joe: No chance.' is read as Joe. Ink diverts '-> END' are taken out. '#' is a
    tag only when it is not followed by a digit ('#1' stays).
R2. Speaker column: SpeakerID, CharacterID and similar are recognised; a column whose value differs on every row (a row
    key) is never taken as the speaker. When fewer than two characters can be checked, the report still lists all.
R3. No shared module list in the reader.
R4. --gate: (a) exits 2 when the script could not be checked at all; (b) stops only on strong flags NOT in an accepted
    list: a file of reviewed flags (characterguard_accepted.txt beside the script, keyed by a hash of the block's text,
    written by --accept-current). The density rule (old R5) is dropped.
R5. Counting: all dash forms (–, —, ―, --, a spaced ' - ') count as one dash; '...' and '…' count as one full stop.
    This changes every score, so all four thresholds are set again by the v0.2 rules on the 7 calibration plays only
    (gap 95th / 99.5th; unlike-own-lines 97.5th / 99.5th), and v0.2's L1, L2, L3, L6, L7, L8 are re-run once each.
R6. The second score is renamed "unlike their own other lines" and the "generic or modern voice" sentence goes.
R7. Reasons: show the count against the expected count ("3 here, about 0.2 expected"), skip pronouns and forms of address,
    and the report says not to edit to these numbers. The report shows 3, the .json copy 6.
R8. --out x.json no longer overwrites the report: the data copy is <name>.voice.json.
R9. Docs: README says plainly that flattened, generic or polished-pastiche drift is mostly missed (the reviewer's probes:
    1 of 7 and 0 of 12 flattened blocks flagged), that one character's scores move when another's lines change, that the
    example's strong flag is an in-character scene (a known false alarm), and the gate odds as about half of scripts.
    FIX_LOOP_PROCEDURE says its guard step used development code that is not shipped.
Lines: L1, L2, L6 as v0.2 (FA <= 10%, caught >= 50%); L7 as v0.2 (block share >= 50%; expected to fail again); L3 and
L8 reported; G1: with an empty accepted list, the gate stops at most 2 of the 4 clean held-out plays (as v0.2; the
accept list is the fix for meant flags, not a lower stop rate); U1: unit tests for R1-R8, each broken on purpose.
Limits: same as v0.2; plus the fourth review's probes are not re-run here (they are its author's, not shipped).

## Amendment 2 (2026-11-12 21:58 UTC): code frozen before any L run
Thresholds set again on the 7 calibration plays by v0.2's rules (results/calibration_v021.json): gap 1.83 / 3.02,
unlike-own-lines 1.80 / 2.25 (v0.2: 1.82 / 3.02 / 1.80 / 2.25). 24 unit tests pass; each new fix broken on purpose and
its test failed (one test, V017, had to be tightened first: with a named speaker column the row-key guard was never
reached; it now also checks a table whose only name-like column is a row key). Code fingerprint b361a2cfc556f9a3.
