# Pass lines for v0.4 (the story-writing kit), written before any run

Written 4 Dec 2026 by an AI (Claude), before any of these tests was run. Failures are kept and reported. Owner's word to
build the plan: 4 Dec 2026 17:42 UTC. Plan: the CharacterGuard rebuild plan (Claude Doc, 4 Dec), steps 1 to 15.

## Material
- Plays: 13 public-domain plays from Project Gutenberg, 1902 to 1919 (`evidence/v0.4/plays.py`). Split fixed here, before
  any run: calibration = Major Barbara, Heartbreak House, The Playboy of the Western World, The Silver Box, Strife,
  Justice, The Admirable Crichton; test = Pygmalion, The Doctor's Dilemma, Man and Superman, Joy, The Eldest Son,
  The Fugitive. Every flag line is set on calibration plays only and then tested once on the test plays.
- Modern human text for the phrase list: the human texts of acmc/multi_domain_ai_human_text (test split, English, 150+
  words), the same set as v0.3.
- A fixture story written for the record tests (`tests/fixtures/story_mill/`), 12 scenes, with its record, briefs and
  cards. It is AI-written and checked by hand; it tests the code, not the writer.

## Tests of the tools (AI alone)
| Line | Test | Pass line |
|---|---|---|
| C1 | Casting distance. In each test play, every character with 1,500+ words gives two samples of 420 words (the size of a seven-scene audition): one from the first half of their lines, one from the second. For every ordered pair of different characters A, B in a play: A's first sample is nearer A's second sample than B's first sample. | At least 75% of pairs |
| C1b | The "too close" line for auditions, set on calibration plays at the 10th percentile of different-character distances (420-word sample against a 1,250-word bank); "too far" at the 99th. On test plays, report the share of different-character pairs called too close and of same-character pairs called too far. | Reported only |
| V1 | Voice check against a kept bank. Bank = a character's first 1,250 words. Probes = the rest of their lines in blocks of 200 words (in-voice), and 200-word blocks of another character in the same play claimed as them (planted). Score = distance to own bank minus the smallest distance to another cast bank. Flag line = the 92.5th percentile of in-voice scores on calibration plays. | Test plays: false alarms at most 10%, planted blocks caught at least 50% |
| S1 | Sound-alike. Pairs of characters in a test play with 2,500+ words each. Bank = first 1,250 words; "recent" = the next 600 words. Untouched pairs: the two recent samples as written. Flattened pairs: B's recent sample is half B's lines and half A's (lines from after A's recent sample), interleaved. Flag when the recent pair distance is below the 10th percentile of different-character recent-pair distances on calibration plays. | Flattened pairs flagged at least half the time; untouched pairs at most 10% |
| G1 | Each phrase-rule group on modern human text. | A group is switched on only at 1 hit or fewer per 1,000 words; groups above stay off and are listed |
| P1a | Record check, code level. 40 contradictions planted one at a time into the fixture story's record or scenes, 5 of each kind the code claims (speaker not there, dead speaker, journey too fast, object from the wrong holder, keyed fact changed, acting on an untold fact, unaware but told, pay-off with no set-up). Also the 12 clean scenes. | At least 70% caught (we expect all: these are the kinds the code is built for); at most 1 false conflict per 10 clean scenes |
| P3 | End-of-story pass: 10 pay-offs removed from the fixture story, one at a time. | At least 7 listed as unpaid |

## Needing a written story (API) or people: not run in this step
P0 (a fresh reader lists facts in 20 scenes; 85% in the record), P1 on agent-written stories (40 planted, 70% caught), P2
(contradictions 40+ scenes after the fact; 50%), Q1 (critic: 30 planted faults; quoted 60%; clean scenes 1 spot or
fewer on average), D1/D2, D3, N1, N2, Q2, H1, A1/A2, M1, R1/R2 and X1 keep the lines written in the plan. They need the
three-arm story runs (API money beyond the owner's current cap) and human readers, and are run only on the owner's word.

## What a pass does and doesn't mean
A pass here means the code finds what it was built to find in old plays and in a fixture story. It says nothing about
whether a story written with the kit reads well or reads human. Only readers can say that.

## Attempt 2 for C1, V1 and S1 (added 4 Dec 18:02 UTC, after attempt 1 failed all three; before running attempt 2)
Attempt 1 (raw Cosine Delta between two texts) failed C1 (65.5%), V1 (false alarms 15.2%) and S1 (flattened 41.7%); kept in
RESULTS_v0.4.md. Attempt 2 changes only the distance, to the one the drift checker already uses and that passed its own
tests: in each of the engine's two spaces, the distances from a sample to every bank in the cast are put on the cast's
own scale (minus their mean, divided by their spread) before the two spaces are averaged. C1 compares A's second sample
with A's first-sample bank and B's first-sample bank on that scale; V1's score becomes own scaled distance minus the
nearest other's. S1 is not re-run: a two-person story has no cast to scale against, so S1 keeps attempt 1's result. Same
pass lines. This
is the last attempt: a check that fails it ships off by default as a note-only tool, and says so.

## Trial T1 (owner's yes 4 Dec 18:04 UTC, cap $10): a pilot, reported only
One premise, 6 scenes, three arms, all on the same model through the owner's API runner, each arm in fresh calls:
A plain agent with a fair prompt (distinct voices asked for); B the kit's files only (bible, cards, briefs, craft card,
one-line story so far; no code checks, no critic); C the full kit (B plus the record, the brief check, the scene check,
a separate critic call and one revise round). Auditions are skipped in all arms (no person to pick). Measured:
- T1-D: blind speaker naming by a fresh AI reader: 12 unnamed speeches per arm (main characters, 8+ words, seeded pick),
  with 2 other known lines per character from the same story. Share named right, per arm.
- T1-N: a fresh AI reader picks "which scene reads more like a person wrote it" for each scene, C against A and C against
  B, order randomised. Count of C's wins out of 6 each.
- T1-H: AI habits, phrase-list hits and narration evenness per arm (code); record-check problems in C (code).
Six scenes and AI readers can show only a large gap and settle nothing; this decides whether the full run is worth its
cost. Nothing is tuned after seeing it.
