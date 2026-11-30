# CharacterGuard: pass lines (the VoiceGuard engine, developer use)
Plays: 7 Gutenberg plays never used in VoiceGuard's earlier tests, picked by random.Random(20261109).sample from the 11 that parse
into 3+ characters with 1,500+ words each: 1097 Mrs Warren's Profession, 1515 Merchant of Venice, 1519 Much Ado, 1523 As You Like It,
1526 Twelfth Night, 3618 Arms and the Man, 383 She Stoops to Conquer. Same harness as 30 Oct (rivals.py, seed 11, 20 slices per character per size).
Line 1 (release line): VoiceGuard's right-character rate beats char n-grams + SVM at BOTH 250 and 1,000 words.
Reported but not a pass line: mpnet and Style-Embedding (30 Oct mpnet tied VoiceGuard at 1,000 words), an older in-house method, 50 words.
AI-made (Claude).

## Line 2, drift catch (written before the run)
Plays: the 4 parsed fresh plays NOT used in line 1 (1929 School for Scandal, 3543 Heartbreak House, 8121 Ghosts, 854 A Woman of No
Importance), so nothing is tuned on them. Each character's voice is built from half their lines (alternating blocks of 5 speeches);
scenes come from the other half. In-voice scene: 250 words of the character's own held-out lines, claimed as them. Drifted scene:
250 words of another character in the same play, claimed as the first. Drift score = how far the claimed voice is behind the
nearest other voice in the cast (the gap check() uses). 30 scenes of each kind per character, seed 7.
Pass: drift-catch AUC >= 0.75 at 250 words. Reported, not pass lines: 1,000 words; half-drifted scenes (first half own, second half
another's); the SVM rival's margin on the same scenes.

## Line 3, reasons are faithful (written before the run)
For each drifted 250-word scene, take explain()'s top 3 plain-word reasons ("uses X more/less often than C"). A reason is faithful
when C's own HELD-OUT lines (not the half the voice was built from) agree with its direction against the scene.
Pass: >= 80% of reasons faithful. Also reported: the share for in-voice scenes (reasons there are expected to be noise).

## Line 3b, added 9 Nov after line 3 ran (written before 3b ran)
Line 3 passed (100% of reasons on drifted scenes held up) but in-voice scenes scored 99.8% too, so it cannot tell good reasons from
noise: it is too easy and is reported as weak. Stronger test: for each drifted 250-word scene, apply ALL of coach()'s suggested
changes, then ask an independent judge (the char n-gram SVM, which VoiceGuard does not use) whether the scene moved toward the
claimed character. Pass: the SVM margin improves in >= 70% of drifted scenes. Same 4 held-out plays, seed 7.

## Line 4, the finished writer tool flags drift with few false alarms (written 9 Nov before the run)
The writer tool learns every character from the script itself (each block of about 250 words is checked against a voice
built from the rest of that character's lines, so nothing needs training). Its flag threshold is set on the 7 line-1 plays
only, at about 5% false alarms. It is then tested on the 4 held-out plays: in each play and each of 5 seeds, one block of
another character's lines (about 250 words) is planted under each character's name, and the tool checks every block.
Pass: false alarms (real blocks flagged) <= 10% AND planted blocks caught >= 50%.
