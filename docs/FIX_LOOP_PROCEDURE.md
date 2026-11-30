# CharacterGuard fix loop: the working procedure
AI-made (Claude), 2026-11-11.
**Everything below rests on tests judged by AI readers only (tests 3 to 7, 11 Nov 2026). No person has judged the lines.**

## The rule in three lines
1. **Give the writer the character's real lines first, then keep the first draft.** A writer who has the lines in view
   writes the best version straight away. Feedback of every kind we tried made such a draft no better, and the writer's
   own second pass made it worse more often than better (tests 3, 4, 5).
2. **Where the writer cannot have the lines, run the notes loop below.** That is a line written from memory, or by a
   writer who was not given the reference. There a reader's notes make the line clearly better in voice (tests 6, 7).
3. **Never steer a rewrite by the counted voice score.** On passages of this size the counts do not agree with blind
   readers (test 3), and a writer chasing the score stuffs pet words. The counts are guards only: meaning kept, no
   stuffing.

## The notes loop (for a line written without the character's lines)
**Step 1. A reader who has the character's real lines writes notes.** The reader rewrites nothing and suggests no
wording. Its instruction, as tested:

> Judge the rewrite as a reader who knows this character only from the real lines. Give two things.
> 1. overall: at most two sentences on how this character talks, as the real lines show it, that the rewrite misses.
>    Describe the manner (sentence length and rhythm, how they open, how they address people, the kind of words and
>    images they use, their temper). Leave it empty if the rewrite already sounds like the character.
> 2. spots: at most 5 spots that most clearly fail, and only spots that clearly fail. Quote each exactly and give its
>    kind: "stuffed" (pet words or catchphrases used more than the character would), "flat" (anyone could say it),
>    "meaning" (says something different from the original, drops a point or adds one), "other-voice" (sounds like a
>    different kind of person), with one sentence on what is wrong, pointing to how the real lines do it.
> If nothing clearly fails, give no spots; that is a normal, welcome answer. Do not hunt for faults to fill the list.

**Step 2. If the reader found nothing, change nothing.** (10 of 64 weak drafts; the draft stands.)

**Step 3. A reviser revises once, with the notes in hand.** Its instruction, as tested:

> Revise the draft in the light of the notes: cure each named spot, and apply the overall note wherever it bears on the
> draft. Change nothing the notes give you no reason to change. Keep what each original speech says (drop nothing, add
> nothing new). Do not swap one fault for another: a habit the notes mention must not turn up in every line, and no
> flat wording. Keep the passage to the draft's length (within 3%).

**Step 4. Guards.** (In the tests this step used development code that is not shipped in this package: the meaning check needs a separate model. Without it, ask the reviewer to check that the fix says the same thing.) Score the draft and the fix with the tool: meaning (closeness to what the original says) and the
stuffed-word count. If the fix loses more than 0.03 in meaning or adds stuffed words, keep the draft. In the tests the
fix cost about 0.01 in meaning on average and did not add stuffing; about 1 fix in 6 lost more than 0.03 on its own.

**One round only.** A second round was not tested.

## What to expect (AI readers, a private game script, 8 characters, 64 weak drafts)
- The fix with notes beat the weak draft 40 times to 5, and beat a fix made without notes 42 to 8 (test 6).
- With the length held equal it still beat the fix without notes 40 to 11, and won 18 to 8 when it was the shorter
  text. So the gain is voice, not length (test 7).
- It still lost to a first draft by a writer who had the lines, 6 to 19. That is why rule 1 comes first.
- A second pass with no notes did nothing (2 to 2, 6 not steady).

## Where it does not help
- **Quiet voices.** Characters with clear marks on the surface gain most (an archaic "thou" and "Hm", plain
  uncontracted speech). One quieter character gained nothing in either test and another little.
- **Strong drafts.** The same reader faulted only 13 of 64 drafts by a writer who had the lines, and fixing those made
  them worse (5 to 1 for the first draft).
- **Content problems.** Putting another speaker's words in a character's mouth sometimes has no good answer; notes
  about what is said, rather than how, do not help.

## Not known
- Whether the overall note or the named spots do the work.
- Whether a cheaper writer who has the lines writes drafts weak enough for the loop to help.
- Whether a person would agree with the AI readers. The owner chose AI readers only (11 Nov).

## Where the evidence is
The raw runs used a private game script, so they are not published here. Their numbers are summarised above.
