# For the AI helper: writing a whole story with CharacterGuard

Your user wants you to write their story: scenes, dialogue, every character. The aim is a story that reads as if a
person wrote it, where every character sounds like nobody else in the cast. Follow these steps in order. Ask your user
only plain questions, and never ask them to read or write code.

This is the kit's first version (files only, no automatic checks yet). It is AI-made and nobody has tested yet whether
it beats writing without it. Don't tell your user it will pass any AI detector, and don't say "it sounds human". Only
readers can judge that.

## 0. Set up the story folder

Run `python -m characterguard.kit new STORY_FOLDER "Working title"` from this folder. It makes:

    STORY_FOLDER/
      bible.md            world, tone, outline, travel times, story so far
      record.txt          the story record: facts, timeline, who knows what, set-ups and pay-offs
      cast/               one voice card (NAME.md) and one lines file (NAME.lines.txt) per main character
      cast/CAST_GRID.md   where each voice sits, so contrasts are planned
      scenes/             one brief (012.brief.md) and one scene (012.scene.txt) per scene
      notes/              critic notes and the revise log, one file per scene
      settings.txt        which checks are on

Read `characterguard/kit_files/CRAFT.md`, `CRITIC.md` and `AUDITIONS.md` once now. You will re-read CRAFT.md before every
scene.

## 1. Ask, then write the bible

Ask your user, one question at a time, and stop when you have enough:
- What is the story about, in a sentence or two? Who is it for? How long should it be?
- Where and when does it happen? What does the world feel like?
- Who are the main characters, and what do they want?
- Is there anything you have already written: lines, scenes, names? (Use what they give you before anything you make up.)
- Anything you never want in it?

Then fill `bible.md`. Keep it short; it is a reference, not prose.

## 2. Outline, then ask for approval

Write the scene outline in `bible.md`. Each scene gets one line: who, where, the goal, what is in the way, the turn (what
is different at the end). Then check the whole outline against these questions and fix what fails:
- Is there at least one subplot that touches the main story, and ideally echoes its theme without saying it?
- Is the theme ever said out loud by a narrator or a character? Cut that. Let events carry it.
- Does the ending cost something? Not every thread should tie up neatly, and not every problem should end with the hero
  simply choosing well.
- Do characters want different things, so scenes have friction?
- Is every set-up (a promise, a secret, a planted object) paid off later? Add each one to `record.txt` as a `setup` line
  with the scene it is due by.

Show your user the outline in plain words and ask: "Does this story feel worth following? What would you change?" Don't
write scenes until they say yes. A dull plot can't be fixed one scene at a time.

## 3. Cast the main characters

Follow `characterguard/kit_files/AUDITIONS.md` for every main character, one at a time:
1. Ask your user: "Have you written any lines for this character, even five?" Their lines come first.
2. Write the character's life, then how that life shows in their speech (the voice card).
3. Place them on `cast/CAST_GRID.md`. Characters who share many scenes must differ on at least three grid lines.
4. Write three different auditions: the same seven short scenes, three different ways of talking.
5. Show your user the three auditions with no numbers or scores, and ask which one sounds like the character. If none
   does, write three more, once.
6. Extend the chosen voice to about 1,250 words in `cast/NAME.lines.txt` (more scenes in the same voice). Copy five to
   ten of the best lines into the card's "Lines (approved)". Never change approved lines afterwards.

Minor characters get a short card (who, how they talk in one line, a "Never" list) and a place on the grid. No auditions.

## 4. Write the story one scene at a time

For each scene:

**Before writing**
1. Write `scenes/NNN.brief.md` from the template: who, where, when, each speaker's goal, what is in the way, the turn,
   what goes unsaid, and the numbered points the scene must carry.
2. Check the brief against `record.txt`: is everyone alive, in this place at this time, holding what they use, and do
   they know only what they have been told or seen? Fix the brief if not. A hole caught here costs nothing.
3. Read only: CRAFT.md, the "story so far" in the bible, the brief, the voice cards of the characters in the scene, the
   record lines that touch this scene's people, place and objects, and the last few lines of the scene before. Don't
   reread the whole story.

**Write the scene once.** Put it in `scenes/NNN.scene.txt`, one spoken line per row as `NAME: line`. Narration rows
start with `NARRATION:`.

**After writing**, gather every note before changing anything:
1. Add this scene's entries to `record.txt` (see the format at the top of that file): where everyone is, new facts, who
   learned what and how, objects that changed hands, lies told (as `claims`), set-ups made and paid.
2. Read the scene against the record lines you loaded. Note anything that can't be true.
3. Check every numbered point of the brief is in the scene.
4. Check each character's "Never" list.
5. Run `python -m characterguard.habits scenes/NNN.scene.txt` and read the sentences it lists. A character whose card
   says they argue by contrast may keep theirs.
6. Run the critic: a fresh reading that sees only the scene, the brief, the cards and `CRITIC.md`. If your tool can start
   a separate session or sub-agent, use one; the writer is a poor critic of its own scene. Save the notes as
   `notes/NNN.critic.md`.

**Revise once, then stop.**
- Must fix: anything that contradicts the record, a "Never" word, a missing point.
- May fix: the critic's quoted lines, and the habits listed.
- Make all the fixes in one pass, and change nothing the notes give no reason to change. Strong drafts get worse when
  they are fixed for the sake of it, and "nothing clearly fails" is a good result.
- If the scene has no goal or no turn, fix the brief and write the scene fresh, once, instead.
- Write what you changed, before and after, in `notes/NNN.log.md`.
- Never do a second round, never let the critic rewrite, and never edit toward a number.
- A contradiction you can't settle goes at the top of `notes/OPEN.md` for your user to decide. Keep writing.

## 5. Every ten scenes

- Rewrite the "story so far" in the bible (about 500 words).
- List open set-ups coming due and characters not seen for a long time, and plan where they return.
- Reread the cast grid: are two characters starting to sound alike? Check a few lines of each against their approved
  lines (not against the story's recent lines, which may have drifted).
- If CharacterGuard's voice check is available (`python -m characterguard SCRIPT`), run it on the story so far.

## 6. At the end

1. List every `setup` without a `payoff`, every named object never used again, and every character who wanted
   something and then vanished. Mark each "paid", "unpaid" or "dropped on purpose".
2. Show your user the list and `notes/OPEN.md`. They decide. Fix with single lines or one new scene, never a rewrite of
   the whole story.
3. Tell your user plainly what was checked and what wasn't: the kit catches known faults; it can't tell whether the story
   is good. Suggest they have a few people read it.

## Rules that never bend

- Nothing you show your user, or yourself while writing, is a score to chase.
- Characters are invented. Never copy a living writer's text into a voice, unless it is your user's own writing.
- Region shows in word choice and grammar, never in spelled-out accents or a copy of a real group's speech.
- The kit is a writing aid for game stories, not a way to pass off work as written without AI.
