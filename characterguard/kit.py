"""CharacterGuard story-writing kit (v0.4, first version: files only).

  python -m characterguard.kit new STORY_FOLDER "Working title"
      make a story folder for an AI helper to write in (see AGENT_WRITE.md)

The kit is a set of files the AI helper follows: a writing guide, a craft card, a critic checklist, casting steps, and
templates for the story bible, the story record, voice cards and scene briefs. Its checks are added step by step, each
behind its own line in the story's settings.txt. AI-made (Claude), 2026."""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, 'kit_files')
STORY = os.path.join(FILES, 'story')
GUIDES = ('CRAFT.md', 'CRITIC.md', 'AUDITIONS.md')

def new(folder, title='Untitled story'):
    """Copy the story templates into `folder` (which must be new or empty) and put the title in the bible.
    Returns the list of files made, relative to the folder."""
    if os.path.exists(folder) and (not os.path.isdir(folder) or os.listdir(folder)):
        raise FileExistsError(f"{folder} already exists and is not empty; pick a new folder so nothing is overwritten.")
    shutil.copytree(STORY, folder, dirs_exist_ok=True)
    bible = os.path.join(folder, 'bible.md')
    with open(bible, encoding='utf-8') as f: text = f.read()
    with open(bible, 'w', encoding='utf-8') as f: f.write(text.replace('# TITLE', '# ' + title.strip(), 1))
    made = []
    for root, _, names in os.walk(folder):
        made += [os.path.relpath(os.path.join(root, n), folder).replace(os.sep, '/') for n in names]
    return sorted(made)

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 2 or argv[0] != 'new':
        print(__doc__); return 2
    folder, title = argv[1], ' '.join(argv[2:]) or 'Untitled story'
    try: made = new(folder, title)
    except FileExistsError as e: print(f"CharacterGuard: {e}", file=sys.stderr); return 2
    print(f"CharacterGuard: story folder ready at {folder} ({len(made)} files). Next: follow AGENT_WRITE.md, step 1.")
    print(f"  Guides to read: " + ', '.join(os.path.join(FILES, g) for g in GUIDES))
    return 0

if __name__ == '__main__': sys.exit(main())
