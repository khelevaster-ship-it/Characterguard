# For the AI helper: writing a whole story with CharacterGuard

Your user wants you to write their story: scenes, dialogue, every character. The aim is a story that reads as if a
person wrote it, where every character sounds like nobody else in the cast. Follow these steps in order. Ask your user
only plain questions, and never ask them to read or write code.

The kit is AI-made, and nobody has yet tested whether it beats writing without it (evidence/ says what has been
measured). Don't tell your user it will pass any AI detector, and don't say "it sounds human". Only readers can judge
that.

## 0. Set up the story folder

Run `python -m characterguard.kit new STORY_FOLDER` from this folder (a title is optional; you set it in step 1). It makes:

    STORY_FOLDER/
      bible.md            world, tone, travel times, outline, a line per scene, story so far
      record.txt          the story record: facts, who is where, who knows what, who holds what, set-ups and pay-offs
      cast/               one card (NAME.md) and one lines file (NAME.lines.txt) per main character
      cast/CAST_GRID.md   where each voice sits, so contrasts are planned
      cast/auditions/     the auditions, NAME.A.txt, NAME.B.txt, NAME.C.txt
      scenes/             one brief (012.brief.md) and one scene (012.scene.txt) per scene
      notes/              the critic's notes (012.critic.md) and the revise log (012.log.md) per scene; OPEN.md
      settings.txt        which checks are on

Read `characterguard/kit_files/CRAFT.md`, `characterguard/kit_files/AUDITIONS.md` and
`characterguard/kit_files/YARDSTICK.md` (two short scenes by people, marked up) once now. You will re-read CRAFT.md before every scene.
Don't read `CRITIC.md`; it is for the critic.

## 1. Ask, then write the bible

Ask your user, one question at a time, and stop when you have enough:
- What is the story about, in a sentence or two? Who is it for? How long should it be?
- Where and when does it happen? What does the world feel like?
- Who are the main characters, and what do they want?
- Is there anything you have already written: lines, scenes, names? (Use what they give you before anything you make up.)
- Anything you never want in it?

Then fill `bible.md`, with the title on its first line. Keep it short; it is a reference, not prose. Fill the travel
table in hours, and the start block of `record.txt` (who is where, who holds what, and the facts that are true before
scene 001).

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

Follow `characterguard/kit_files/AUDITIONS.md` for every main character, one at a time. In short: their own lines first;
a life and a "Never" list (not yet the voice); a place on the grid; three auditions; the checks; your user picks by ear;
then you fill in the voice from the chosen audition and extend it to about 1,250 words. Minor characters get a short card
with three sample lines. If casting changes what a scene can be, show your user the changed outline lines and ask again.

## 4. Write the story one scene at a time

For each scene:

**Before writing**
1. Write `scenes/NNN.brief.md` from the template: who, where, when, each speaker's goal, what is in the way, the turn,
   what goes unsaid, the facts and objects used, and the numbered points the scene must carry.
2. Run `python -m characterguard.kit brief STORY_FOLDER NNN`. It checks the brief against the record: is everyone alive,
   able to be here at this time, holding what they use, and knowing what they act on? Fix the brief if not.
3. Read only: CRAFT.md, the "story so far" and the last few "scene by scene" lines in the bible, the brief, the cards of
   the characters in the scene, the record lines the brief check printed, and the last few lines of the scene before.
   Don't reread the whole story.

**Write the scene once.** Put it in `scenes/NNN.scene.txt`, one spoken line per row as `NAME: line`. Narration rows
start with `NARRATION:`. Stage directions go in brackets at the start of a line: `ANNA: (to Ben) Give it here.`

**After writing**, gather every note before changing anything:
1. Add this scene's lines to `record.txt` (the format is at the top of that file): where everyone is, new facts, who
   learned what and how, objects that changed hands, lies told (as `claims`), set-ups made and paid. Add one line to the
   bible's "scene by scene": what changed.
2. Run `python -m characterguard.kit check STORY_FOLDER NNN`. It runs every check that is on in `settings.txt`: the record,
   the cards' "Never" words, copied approved lines, the brief's points, AI habits per speaker, the phrase list, and the
   voice check. Narration is checked separately from speech. It prints notes, never a score.
3. Run the critic: a fresh reading that sees only the scene, the brief, every card in the cast and `CRITIC.md`. If your
   tool can start a separate session or sub-agent, use one; the writer is a poor critic of its own scene. Save the notes
   as `notes/NNN.critic.md` and run `python -m characterguard.kit critic STORY_FOLDER NNN` to check their form.

**Revise once, then stop.**
- Must fix: anything that contradicts the record, a "Never" word, a missing point.
- May fix: the critic's quoted lines, an "Avoids" habit, the AI habits and phrases listed, and a strong voice flag.
- Make all the fixes in one pass, and change nothing the notes give no reason to change. Strong drafts get worse when
  they are fixed for the sake of it, and "nothing clearly fails" is a good result.
- If the scene has no goal or no turn, fix the brief and write the scene fresh, once, instead.
- Write what you changed in `notes/NNN.log.md`, starting with the line `Round 1`: quote each changed line as it was ("Before: ...") and as it is ("After: ..."). The critic check accepts a quoted line that is gone from the scene only when the log quotes it.
- Never do a second round, never let the critic rewrite, and never edit toward a number.
- A contradiction you can't settle goes at the top of `notes/OPEN.md` for your user to decide. Keep writing.

## 5. Every ten scenes

Run `python -m characterguard.kit ten STORY_FOLDER`. It lists open set-ups coming due, characters not seen for a long
time, phrases several characters share, and pairs of characters whose voices are drifting together. Then:
- Rewrite the "story so far" in the bible (about 500 words).
- Plan where the open set-ups and missing characters return.
- For a pair drifting together, reread both cards and their approved lines (not the story's recent lines, which may have
  drifted) before their next scene.

## 6. At the end

1. Run `python -m characterguard.kit report STORY_FOLDER`. It lists every set-up without a pay-off, every object never
   used again, every character who wanted something and then vanished, and impossible timings, plus every open question.
   Mark each "paid", "unpaid" or "dropped on purpose".
2. Show your user the report and `notes/OPEN.md`. They decide. Fix with single lines or one new scene, never a rewrite of
   the whole story.
3. Run `python -m characterguard.kit export STORY_FOLDER FORMAT` for their game tool (csv, unreal, yarn, ink or script).
4. Tell your user plainly what was checked and what wasn't: the kit catches known faults; it can't tell whether the story
   is good. Suggest they have a few people read it.

## Rules that never bend

- Nothing you show your user, or yourself while writing, is a score to chase.
- Characters are invented. Never copy a living writer's text into a voice, unless it is your user's own writing.
- Region shows in word choice and grammar, never in spelled-out accents or a copy of a real group's speech.
- The kit is a writing aid for game stories, not a way to pass off work as written without AI. Say that AI helped.
