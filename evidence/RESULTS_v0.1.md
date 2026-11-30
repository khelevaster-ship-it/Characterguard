# CharacterGuard: test record (built on the VoiceGuard engine; "VoiceGuard" below means the engine)
Pass lines were written before each run: see PASSLINES.md. The plays come from Project Gutenberg and none were used in earlier VoiceGuard tests.

## Line 1: pick the right character (7 fresh plays, seed 11)
| Words | VoiceGuard | char n-grams + SVM | all-mpnet | Older in-house method | Style-Embedding |
|---|---|---|---|---|---|
| 50 | 41.4% (298/720) | 43.1% | 38.8% | 27.4% | 18.5% |
| 250 | 60.0% (432/720) | 59.2% (426/720) | 62.4% | 40.4% | 19.3% |
| 1,000 | 78.9% (410/520) | 71.7% (373/520) | 76.0% | 53.1% | 17.1% |
PASS as written: VoiceGuard beats SVM at 250 and 1,000 words. Honest reading: at 1,000 words the lead (+7.1 points) is
real (rough 95% range ±5.2). At 250 words it is a TIE (+0.8, ±5.1). mpnet edges VoiceGuard at 250 words. At 50 words nothing works well.
The 30 Oct numbers held up on new plays (1,000 words: 79.5% then, 78.9% now).

## Line 2: catch a line written in the wrong voice (4 other fresh plays, seed 7)
Drift-catch AUC at 250 words: VoiceGuard 0.905 (PASS, line 0.75), SVM 0.960 (better). At 1,000 words: 0.987 against 0.993.
Half-drifted scenes, where only half the scene is off voice: 0.699 at 250 words, 0.845 at 1,000.
Honest reading: VoiceGuard catches drift well, but a plain SVM catches it slightly better. VoiceGuard's edge is the
plain-words reasons and the fix advice, which an SVM cannot give.

## Line 3: are the reasons faithful?
Line 3 as first written: PASS, but the test is WEAK. 100% of the reasons on drifted scenes held up, and 99.8% held up on in-voice
scenes too, so this test cannot tell good reasons from noise.
Line 3b, written after line 3 and before 3b ran: apply all of VoiceGuard's fix advice to each drifted scene, then let the
independent SVM judge. The scene moved toward the character in 94.8% of 330 scenes (PASS, line 70%).
Caveat: the edits are applied mechanically (words added or dropped), not rewritten by a writer.

## What this means for release
Lead claim: picks the right speaker better than the standard SVM baseline at 1,000 words or more, matches it at 250, and
alone among the tested tools tells a writer in plain words what is off and how to fix it, with advice an independent
judge confirms. Do not claim it beats every rival at short lengths, or that it catches drift better than an SVM.

## Line 4: the writer tool flags drift with few false alarms (written before the run)
Threshold set on the 7 line-1 plays (95th percentile, 2.16). Tested on the 4 held-out plays, with 5 seeds and one ~250-word
block of another character planted under each character's name. False alarms 3.7% (52 of 1,416 real blocks; line 10%).
Planted blocks caught 78.5% (102 of 130; line 50%). PASS. Caveat: a planted run can straddle two blocks; a flag on a block
with a planted line at either end counts as a catch.

## The feedback loop (the owner's question, 9 Nov): FAIL, "pleases the score". Files in loop_test/ (in the development archive)
8 passages from the 4 held-out plays, each rewritten so that another character says it. Arm A: an AI writer revises 3
rounds on its own. Arm B: an AI writer revises up to 3 rounds using VoiceGuard's check, reasons and advice. 3 separate
writers per arm. Pass lines in loop_test/PASSLINES.md, written before any rewrite.
1. Outside judge (char SVM): B beat A on 7 of 8 passages. PASS.
2. Mean gain +0.18 (SE 0.013; repeats +0.17, +0.17, +0.21). PASS.
3. Quality: meaning kept 0.875 for B against 0.930 for A (allowed drop 0.05: missed by 0.005). Stuffed-word flags 40 against
   33, though several are names ("Alf", "Alfred"), so this measure is noisy. Over-cut notes 1 against 3. FAIL as written.
4. Blinded AI reader (theatre editor brief): preferred A in 17 of 24 pairs and B in 7, with no ties. It marked meaning lost
   in 10 B rewrites and 0 A rewrites. FAIL (line: B or tie in at least half).
Reading: looping on VoiceGuard moves the lines toward the character's measurable habits (an outside statistical judge
agrees), but writers chase the habits. They pile in the character's pet phrases and drop meaning, and a careful reader
prefers the version written without VoiceGuard. This matches the 31 Oct finding on novel authors.
Release claim: VoiceGuard shows the writer or agent WHERE a character drifts and WHY. Do NOT claim "loop until it's right".
Next idea (not run): a guarded loop. Keep meaning (stop if it drops), allow one revision round, and report habits only, without
"use N more" counts. That would need its own pass lines and a fresh run.

## Guarded loop, round 2 (the owner chose it, same 3 rounds): FAIL. Pass lines in loop_test/PASSLINES_guarded.md
Feedback changed to: meaning check first, overuse warnings for repeated pet phrases, habits described without counts.
Control = the round-1 A writers' r3 files (no VoiceGuard). 3 fresh guarded writers.
1. Outside judge: G beat A on 2 of 8 passages. FAIL.  2. Mean gain -0.077 (SE 0.016), so worse than no VoiceGuard. FAIL.
3. Quality: meaning 0.956 for G against 0.930 for A; stuffed-word flags 14 against 33; over-cut notes 1 against 3. PASS.
4. Blinded reader (fresh): G 12, A 12, no ties. It marked meaning lost in 1 G rewrite. PASS.
Reading: the guards fixed the damage (no more stuffing, meaning kept, and a careful reader rates the result level with
unguided writing), but they also removed the gain. Across both rounds, an able AI writer with the character's
reference lines does as well on its own. VoiceGuard's proven value is FINDING where and why a character drifts (lines 2 and 4),
not steering the rewrite. Untested: whether the loop helps weaker writers or people.
Release claim: "VoiceGuard finds the lines where a character stops sounding like themselves, and says why. Your AI or
writer fixes them using that character's own lines." No claim that looping on VoiceGuard improves the writing.
