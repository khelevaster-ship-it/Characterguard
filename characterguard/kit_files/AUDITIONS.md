# Casting a character

For a short story (under about ten scenes) use the light path at the end instead.

## 1. The person's lines first
Ask: "Have you written any lines for this character, even five?" Put them at the top of the approved lines, unchanged.

## 2. A life, not yet a voice
Fill only the top of the card (`cast/_TEMPLATE.md`): where they come from (region, class, age, job, schooling,
temperament), what they want, what they hide, and the "Never" and "Avoids" lists. Leave the voice lines (sentence shape,
grammar habits, how they argue) empty. They are filled in from the audition your user picks. A card written first would
decide the pick before anyone has heard the voices.

## 3. Place them on the cast grid
Fill their row in `cast/CAST_GRID.md` with the fixed words. Run `python -m characterguard.kit grid STORY_FOLDER` to see
which combinations are taken and which are open. Two characters who share many scenes must differ on at least three
columns.

## 4. Three auditions, the same seven scenes
Write the character three different ways (A, B, C), each true to their life, in `cast/auditions/NAME.A.txt` and so on.
Each plays the same seven short scenes, about 60 words each. Use situations that say nothing about the story's own
events, so you invent no story facts here:
1. refuses a request;
2. explains their job to a child;
3. tells a lie;
4. is caught lying;
5. gives an order in a hurry;
6. tries to make someone laugh;
7. says goodbye.

## 5. Judge, then let your user pick
Run `python -m characterguard.kit audition STORY_FOLDER NAME`. It lists "Never" words, AI habits, a phrase repeated
across most scenes, and how close each audition sits to the voices already cast. Drop any audition that:
- uses a "Never" word or repeats one phrase in most of the seven scenes (a tic, not a voice);
- the check calls too close to an existing character;
- doesn't follow from the life you wrote;
- is a caricature: an accent spelled out, a catchphrase, every line a joke.
You may fix a "Never" word or a slip of fact in an audition. You may not edit an audition to push it apart from another
voice; write a new one instead.

Blind check (skip it for the first character, who has no one to be confused with): if your tool can start a fresh
session, give it the unnamed speeches of each audition next to a few approved lines of each existing character, and ask
"which existing voice is each closest to, or is it new?" An audition it places with an existing character is too close.

Show your user the auditions that are left, in plain words, with no scores. Ask which one sounds like the character. If
only one is left, write two more, once, so they always choose between at least two. If none is left, write three more,
once, and choose the best.

## 6. Fill in the voice, extend and fix
Fill in the card's voice lines from the chosen audition. Extend the voice to about 1,250 words in `cast/NAME.lines.txt`
(same format as the auditions: `// situation`, then `NAME: line`), using situations close to the story but no new story
facts. Check every practice line against `record.txt`. Then copy five to ten of the best lines into the card's
"Lines (approved)". Approved lines never change after this. They are what you read before each scene, and the voice
check compares new lines with this file.

## Minor characters
A short card from `cast/_TEMPLATE_MINOR.md` (who, how they talk in one line, a "Never" list, three sample lines) and a
row on the grid. No auditions. The voice check never judges them, and the story report says so.

## The light path (stories under about ten scenes)
One audition set: two auditions of the seven scenes per main character, your user picks, and the lines file stops at
about 400 words. The voice check needs about 1,250 words, so it stays quiet; the report says so.

## The outline may change after casting
If a voice changes what a scene can be (a character turns out sly, not blunt), show your user the changed outline lines
and ask again before writing.
