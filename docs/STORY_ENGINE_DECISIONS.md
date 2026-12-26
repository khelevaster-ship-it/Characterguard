# Choices that could box the story engine in

The aim is in the [roadmap](../ROADMAP.md): characters, relationships, storylines, quests and consequences created while a game is being played. Some early choices would be cheap now and very
hard to undo later. This page lists them **before** they are made: what would close the door, what we chose, and what that costs. New ones are added here first.

| # | The choice | What would close the door | What we chose | What it costs |
|---|---|---|---|---|
| 1 | What kinds of thing can happen | A fixed list of events, promises and endings inside the engine. A generator could then only fill in blanks | The engine knows no kinds at all. Each game hands it a **word list**: things that can happen, duties it can carry out, and facts it can check. Agreements are put together from those words as data | The engine can't "understand" a word, so each game must supply its meaning |
| 2 | How new things get in | Built-in rules writing straight into the record, with a generator bolted on later | **One door.** A rule, a character, a player and (later) a model all hand in a *proposal*. The world answers yes or no, with a reason, and both are kept | A few more steps for simple rules |
| 3 | AI text differs from machine to machine | Asking the model again on each player's PC, or on replay | A proposal is an **input**, like a player's command. It is recorded once, sent to everyone, and read back on replay. The model is never asked twice | One machine has to do the proposing, or a server |
| 4 | Who decides | A story part that can set what someone does, or change the world itself | The engine has **no way to make anyone do anything**. It can ask. The character's own mind says yes, no, or yes and later breaks it | Good stories will sometimes be refused. We count that and accept it |
| 5 | What an agreement looks like | One giver, one receiver, one ending | From the first day: any number of parties, duties running either way, and several endings, each with its own meaning (kept, broken, no longer needed) | The first test uses one of each, so most of the shape goes untested at first |
| 6 | Who can take part | Only people | A party is a kind and a number: a person, a family, a band, a god, an animal, a place | Every record is a little larger |
| 7 | Truth and belief | One yes or no for "knows it" | What happened, who knows it, how they learned it, and **which version they were told** are kept apart, so lies and mistakes can come later | The version is always "the true one" for now |
| 8 | What is forgotten | Dropping old events by age. History can't be got back | An event is kept while anyone alive knows it, anything standing depends on it, or it caused something that is kept. What is dropped is counted | The record grows. Its size has a limit that is tested |
| 9 | What a "good story" is | A set of plot shapes, or a score for drama, inside the engine | None in the engine. Whatever spots or ranks stories reads the record from outside and can be swapped | The engine by itself can't say which stories are good |
| 10 | Saved games | A saved format that throws away words it doesn't know | A version number, and unknown words are carried along untouched | Older versions can hold things they can't show |
| 11 | Ties to one model or one game | Prompts, a model's quirks or one game's rules inside the engine | None. It is plain C++ with nothing else needed, and a game links to it through the word list | Each game writes its own link |
| 12 | What people are after | A fixed list of goals inside the engine, or goals worked out afresh each day with nothing kept. The first can't take a new intention from a generator. The second leaves nothing to follow | A **want** is kept in the record: who, a word, about whom, what brought it on, and the endings the world can check. It comes in by the same door and gets the same yes or no: the world can refuse it, and so can the person whose want it would be. It makes nobody act. Their own mind reads it and does something about it, or doesn't | Each game has to say what a want makes people do. A want from a model must be recorded and sent to every player, like any other proposal (3) |
| 13 | What a full mind lets go of | One rule for everybody, fixed in the engine | Weights the game sets: what they did, what they saw, what they only heard. The one fixed rule is that nobody forgets why they want something while they still want it | The game has to choose its weights with care. Ours first filled every mind with the deaths of strangers |

**One real limit, on purpose.** A generator can mix what a world can already do in ways nobody planned. It can't make a world do something the world has no way to do. If a world has
no boats, a proposal about a boat is refused. More kinds of story then come from giving the world more abilities, and each new ability makes every earlier one worth more.

**Not decided yet**

- Whether a model's proposals run on one player's machine or on a server when several people play.
- How much history a long game keeps once everyone who knew it has died.
- Whether a character may make up a lie, or only pass on a changed version of something true.
