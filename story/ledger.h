// CharacterGuard's story ledger (steps E1 and E2 of ROADMAP.md): what happened, who knows it and how, what caused it, and what
// people have agreed to until something the world can check. Plain C++17, whole numbers, nothing else needed.
//
// It knows no game. A game hands it words (what can happen, what someone can do for another, what can be checked) and answers
// four questions about them (class Judge below). It never changes the game and has no way to make anyone do anything.
// Why it is shaped this way: docs/STORY_ENGINE_DECISIONS.md.
#pragma once

#include <cstddef>
#include <cstdint>
#include <map>
#include <string>
#include <vector>

namespace story
{
	/** Someone or something that can take part: the kind is the game's (a person, a band, a god, a place), the number its own. */
	struct Party
	{
		std::int32_t Kind = 0;
		std::int32_t Id = -1;
		bool operator==(const Party& O) const { return Kind == O.Kind && Id == O.Id; }
		bool operator!=(const Party& O) const { return !(*this == O); }
		bool operator<(const Party& O) const { return Kind != O.Kind ? Kind < O.Kind : Id < O.Id; }
		bool IsSet() const { return Id >= 0; }
	};

	/** The words in use, by number. Saves hold the words themselves, so a word this build doesn't know is carried, not lost. */
	class Words
	{
	public:
		/** The word's number (added when new). A word is letters, digits and _ only: anything else becomes _. */
		std::int32_t Of(const std::string& Word);
		/** The word's number, or -1 when nobody has used it. */
		std::int32_t Find(const std::string& Word) const;
		const std::string& Name(std::int32_t Number) const;
		/** A number made from the word itself, so a fingerprint doesn't hang on the order words were first used in. */
		std::uint64_t Code(std::int32_t Number) const;
		std::int32_t Count() const { return static_cast<std::int32_t>(List.size()); }

	private:
		std::vector<std::string> List;
		std::vector<std::uint64_t> Codes;
		std::map<std::string, std::int32_t> ByWord;
	};

	/** The ledger's own words, the same numbers in every game (added first). */
	enum Own : std::int32_t { Asked, SaidNo, Agreed, Ended, BrokeWord, PartyGone, OwnCount };

	struct Event
	{
		std::int32_t Id = -1;
		std::int64_t Time = 0;                 // the game's own whole ticks
		std::int32_t Word = 0;
		Party Place;
		std::vector<Party> Who;                // whoever it happened to or was done by, in the word's own order
		std::int64_t Amount = 0;
		std::int32_t Weight = 0;               // how much it matters to people, 0 to 100 (the game's)
		std::vector<std::int32_t> Causes;      // earlier events, each sharing a party or the place with this one
		std::int32_t Agreement = -1;           // the agreement it is about
		std::int32_t Detail = -1;              // a second word: how, why, or what kind (-1 none)
	};

	enum class How : std::uint8_t { TookPart, Saw, Told };

	/** One thing one party knows. */
	struct Known
	{
		std::int32_t Event = -1;
		How By = How::TookPart;
		Party From;                            // who told them
		std::int64_t Time = 0;                 // when they learned it
		std::int32_t Version = 0;              // 0: as it happened. (Room for a changed telling: decision 7)
		std::int32_t Weight = 0;               // the event's
	};

	/** What one party will do for another, over and over, while an agreement stands. */
	struct Duty
	{
		std::int32_t Word = 0;
		Party By, To;
		std::int64_t Amount = 0;
	};

	/** Something the game can check. */
	struct Fact
	{
		std::int32_t Word = 0;
		Party About;
		std::int64_t Amount = 0;
	};

	/** An agreement is over the first time one of its facts holds; Meaning is a word for what that ending is. */
	struct Ending
	{
		Fact When;
		std::int32_t Meaning = 0;
	};

	/** The one door (decision 2): a rule, a character, a player or a generator hands this in, and it is an input, as a player's
	 *  command is (decision 3): kept, sent to everyone, read back on replay. */
	struct Proposal
	{
		std::int32_t Id = -1;                  // (given by the ledger)
		std::int64_t Time = 0;
		std::int32_t Source = 0;               // a word: what handed it in
		Party From;                            // who asks
		Party Place;
		std::vector<Party> Parties;            // everyone who must say yes (From included)
		std::vector<Duty> Duties;
		std::vector<Ending> Endings;
		std::vector<std::int32_t> Causes;
	};

	enum class Verdict : std::uint8_t { NotPossible, SaidNo, Agreed };
	struct Answer
	{
		Verdict What = Verdict::NotPossible;
		std::int32_t Reason = 0;               // a word
		Party By;                              // who said no
		std::int32_t Agreement = -1;
		std::int32_t Event = -1;
	};

	struct Agreement
	{
		std::int32_t Id = -1;
		std::int32_t Source = 0;
		std::int64_t Since = 0;
		std::vector<Party> Parties;
		std::vector<Duty> Duties;
		std::vector<Ending> Endings;
		std::int32_t MadeBy = -1;              // the event that made it
		std::vector<std::int64_t> Done;        // by duty: how much was done in all
		std::vector<std::int32_t> Times;       // by duty: how many times
	};

	/** Something one party is after, until an ending holds (decision 12). It makes nobody do anything: the game's own minds read it and act, or don't.
	 *  Handed in by the same door as an agreement, with the same yes or no. What came of it is every event with MadeBy among its causes. */
	struct Want
	{
		std::int32_t Id = -1;                  // (given by the ledger)
		std::int32_t Source = 0;               // a word: what handed it in
		std::int32_t Word = 0;                 // what they want
		Party Who, About, Place;
		std::int64_t Since = 0;
		std::vector<Ending> Endings;
		std::vector<std::int32_t> Causes;
		std::int32_t MadeBy = -1;              // the event it began with (given by the ledger)
	};

	class Ledger;

	/** The game's side. It has the last word on everything (decision 4). */
	class Judge
	{
	public:
		/** 0 when the world could carry this out as it stands, else a word for why not. */
		virtual std::int32_t WhyNot(const Proposal& P, const Ledger& L) const = 0;
		/** 0 when this party, by their own mind and what they know, says yes; else a word for why not. */
		virtual std::int32_t SaysNo(const Party& Who, const Proposal& P, const Ledger& L) const = 0;
		/** Whether the fact holds now. */
		virtual bool Holds(const Fact& F) const = 0;
		/** Whether the party is still here to hold to anything. */
		virtual bool IsHere(const Party& Who) const = 0;
		/** 0 when the world could tell whether this want has ended, else a word for why not. (A game without wants needn't answer.) */
		virtual std::int32_t WhyNotWant(const Want&, const Ledger&) const { return 0; }
		/** 0 when this is something they would want, by their own mind and what they know; else a word for why not. */
		virtual std::int32_t WontWant(const Want&, const Ledger&) const { return 0; }
		/** The event that made the fact hold, when the game knows it (-1 not). */
		virtual std::int32_t EventBehind(const Fact&) const { return -1; }

	protected:
		~Judge() = default;
	};

	/** Where the raw record goes, a line at a time (for a separate checker); optional. */
	class Sink
	{
	public:
		virtual void Line(const std::string& L) = 0;

	protected:
		~Sink() = default;
	};

	struct Tuning
	{
		std::int32_t KnowsMost = 64;           // the most one party keeps in mind; the lightest and oldest go first
		std::int32_t WeightOwn = 30;           // how much more a thing weighs to somebody who took part in it, when a full mind has to drop one
		std::int32_t WeightTold = 0;           // and how much more to somebody who was only told (below zero: hearsay fades before what they saw)
		std::int32_t WeightSaidNo = 25, WeightAgreed = 50, WeightEnded = 45, WeightBroke = 65, WeightWanted = 55, WeightWantEnded = 55;
		std::int32_t PartiesMost = 8, DutiesMost = 8, EndingsMost = 8, CausesMost = 8;
	};

	class Ledger
	{
	public:
		Words W;
		Tuning T;
		Sink* Raw = nullptr;                   // (never read back)

		Ledger();

		// What happened ---------------------------------------------------------------------------------------------------------
		/** Writes an event down (its Id is given); everyone in Who who can know things knows it. -1, and nothing written, when a cause is
		 *  missing, later, or shares nothing with it, or time runs backwards. */
		std::int32_t Happened(Event E);
		/** Which kinds of party can know things (people, by default none). */
		void CanKnow(std::int32_t Kind) { Knowers.push_back(Kind); }
		/** Whether an earlier event may stand as a cause of one with these parties and place. */
		bool CanCause(std::int32_t Cause, const std::vector<Party>& Who, const Party& Place, std::int64_t Time) const;
		bool Saw(const Party& Who, std::int32_t Event, std::int64_t Time);
		/** False when the teller doesn't know it, or the listener already does. */
		bool Told(const Party& From, const Party& To, std::int32_t Event, std::int64_t Time);
		/** Dead or gone for good: what only they knew can fade, and what they agreed to is over. */
		void Gone(const Party& Who, std::int64_t Time, std::int32_t Cause = -1);

		// Who knows what --------------------------------------------------------------------------------------------------------
		const Event* Find(std::int32_t Event) const;
		const Known* Knows(const Party& Who, std::int32_t Event) const;
		const std::vector<Known>& AllKnown(const Party& Who) const;

		// Agreements ------------------------------------------------------------------------------------------------------------
		/** The one door. The world is asked first, then each party but the asker. */
		Answer Propose(Proposal P, const Judge& Game);
		/** Ends whatever is over: the first ending that holds, or a party no longer here. */
		void Check(std::int64_t Time, const Judge& Game);
		/** The same for wants alone: for a game whose wants can be settled by a promise that has only just ended. */
		void CheckWants(std::int64_t Time, const Judge& Game);
		void DidDuty(std::int32_t Agreement, std::size_t Duty, std::int64_t Amount);
		/** Someone went back on their word: it ends here. The event's number, or -1. */
		std::int32_t Broke(std::int32_t Agreement, const Party& Who, std::int64_t Time, const Party& Place, const std::vector<std::int32_t>& Causes);
		/** It can't go on (they have parted, say), and nobody went back on anything. The event's number, or -1. */
		std::int32_t CannotGoOn(std::int32_t Agreement, const Party& Who, std::int64_t Time, std::int32_t Cause = -1);
		const std::vector<Agreement>& Standing() const { return Agreements; }
		const Agreement* FindAgreement(std::int32_t Id) const;

		// Wants -----------------------------------------------------------------------------------------------------------------
		/** The same door: the shape, then the world, then the one whose want it would be. (Answer.Agreement is the want's number.) */
		Answer Intend(Want P, const Judge& Game);
		/** They stop: they gave up, let it go, or found another way. The event's number, or -1. */
		std::int32_t GiveUp(std::int32_t Want, std::int64_t Time, const Party& Place, std::int32_t Meaning, const std::vector<std::int32_t>& Causes);
		const std::vector<Want>& Wanting() const { return Wants; }
		const Want* FindWant(std::int32_t Id) const;
		/** The want this party has with this word about that party, or null. */
		const Want* WantOf(const Party& Who, std::int32_t Word, const Party& About) const;

		// Keeping ---------------------------------------------------------------------------------------------------------------
		/** Lets go of events nobody knows, nothing standing rests on, and nothing kept was caused by. How many went. */
		std::int32_t Fade(std::int64_t Time);
		std::size_t EventsKept() const { return Events.size(); }
		std::int32_t EventsEver() const { return NextEvent; }
		std::int32_t EventsFaded() const { return Faded; }
		/** Everything held now, and everything that ever went through. */
		std::uint64_t Fingerprint() const;
		std::string Save() const;
		/** False, and the ledger emptied, on anything it can't read. */
		bool Load(const std::string& Text);

	private:
		std::vector<Event> Events;             // rising id
		std::map<Party, std::vector<Known>> Minds;   // each rising event
		std::vector<Agreement> Agreements;     // standing, rising id
		std::vector<Want> Wants;               // standing, rising id
		std::vector<std::int32_t> Knowers;
		std::vector<Party> Left;               // gone for good, rising: they learn nothing more
		std::int32_t NextEvent = 0, NextProposal = 0, NextAgreement = 0, NextWant = 0, Faded = 0;
		std::int64_t Last = INT64_MIN;
		std::uint64_t Stream = 0x9e3779b97f4a7c15ull;

		bool IsKnower(const Party& Who) const;
		bool Learn(const Party& Who, const Known& K);
		bool RestsOn(std::int32_t Event) const;
		std::int32_t WrongShape(const Proposal& P, const Judge& Game) const;
		Answer Refused(const Proposal& P, Verdict What, std::int32_t Reason, const Party& By);
		std::int32_t End(std::size_t At, std::int64_t Time, std::int32_t Word, std::int32_t Meaning, const Party& First, const Party& Place, const std::vector<std::int32_t>& Causes);
		std::int32_t EndWant(std::size_t At, std::int64_t Time, const Party& Place, std::int32_t Meaning, const std::vector<std::int32_t>& Causes);
		Answer SayWant(const Want& P, Answer A);
		void SayProposal(const Proposal& P, const Answer& A);
		std::int32_t NoShape = 0, NoCause = 0, NoOne = 0, OverAlready = 0;   // (the ledger's own reasons)
		std::int32_t NWanted = 0, NWantEnded = 0, NWantAlready = 0, NWanterGone = 0, NTooLate = 0;
		void OwnWords();
	};

	/** Faults planted on purpose, to prove the checks catch them. 0 in anything real; only a build made with STORY_BREAKS can set it. */
	enum class Break : std::int32_t
	{
		None, FalseWitness, TellerDidNotKnow, ToldAfterDeath, CauseAfter, CauseUnconnected, ClosedTwice, LeftOpen, NudgesWorld, NotRepeatable, FadesTooSoon, Count
	};
#if defined(STORY_BREAKS)
	extern Break Broken;
	inline bool IsBroken(Break B) { return Broken == B; }
#else
	constexpr bool IsBroken(Break) { return false; }
#endif
}
