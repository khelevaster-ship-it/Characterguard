# The story ledger

A record of what happened in a simulated world, who took part, who saw it, who was told, what caused it, and what people agreed to do for each other. It's plain C++17 with no dependencies, whole numbers only, and
it knows nothing about any particular game.

- `ledger.h`, `ledger.cpp`: the ledger. A game writes events with `Happened`, says who saw them with `Saw` and who was told with `Told`, and passes every agreement through one door, `Propose`.
- **Wants** come in by the same kind of door, `Intend`: who is after what, about whom, what brought it on, and which endings the world can check. A want makes nobody act. The game's own minds read it and do something about it, or don't.
- `Judge`: the class a game writes to keep the last word. It says why something isn't possible (`WhyNot`), whether a person refuses (`SaysNo`), and whether a promised ending has come (`Holds`).
- `test_ledger.cpp`: its own checks. `python -m unittest tests.test_story_ledger` builds and runs them with whichever of g++ and clang++ is installed.

The ledger never changes the world by itself and never writes a sentence. Why it's built this way, and which choices would be hard to undo: `docs/STORY_ENGINE_DECISIONS.md`. How it was tested, with the marks set
beforehand: `evidence/PASSLINES_story_ledger.md` and `evidence/PASSLINES_wants.md`.

Early work, made with AI help. It isn't in any game yet.
