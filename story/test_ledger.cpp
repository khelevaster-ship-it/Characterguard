// The ledger's own checks, on a small made-up world of sailors (nothing to do with any game). Built and run by
// tests/test_story_ledger.py, or by hand: g++ -std=c++17 test_ledger.cpp ledger.cpp && ./a.out
#include "ledger.h"

#include <cstdio>
#include <set>

using namespace story;

namespace
{
	int Failed = 0, Ran = 0;
	void Is(bool bOk, const char* What)
	{
		++Ran;
		Failed += bOk ? 0 : 1;
		if (!bOk) { std::printf("FAILED: %s\n", What); }
	}

	constexpr std::int32_t Sailor = 1, Ship = 2;
	Party Man(std::int32_t Id) { return { Sailor, Id }; }
	const Party Deck{ Ship, 0 };

	/** A ship: anyone may stand another's watch until port, or until a day comes; sailor 9 never agrees; sailor 8 is ashore. */
	struct AShip final : Judge
	{
		std::int32_t StandWatch, Port, Day, NoWord, Wont;
		bool bInPort = false;
		std::int64_t Today = 0;
		std::set<std::int32_t> Ashore{ 8 };
		explicit AShip(Ledger& L) : StandWatch(L.W.Of("stand_watch")), Port(L.W.Of("in_port")), Day(L.W.Of("day_comes")), NoWord(L.W.Of("no_such_word")), Wont(L.W.Of("will_not")) {}
		virtual ~AShip() = default;
		std::int32_t WhyNot(const Proposal& P, const Ledger&) const override
		{
			for (const Duty& D : P.Duties) { if (D.Word != StandWatch) { return NoWord; } }
			for (const Ending& E : P.Endings) { if (E.When.Word != Port && E.When.Word != Day) { return NoWord; } }
			return 0;
		}
		std::int32_t SaysNo(const Party& Who, const Proposal&, const Ledger&) const override { return Who.Id == 9 ? Wont : 0; }
		std::int32_t WhyNotWant(const Want& P, const Ledger&) const override
		{
			for (const Ending& E : P.Endings) { if (E.When.Word != Port && E.When.Word != Day) { return NoWord; } }
			return 0;
		}
		std::int32_t WontWant(const Want& P, const Ledger&) const override { return P.Who.Id == 9 ? Wont : 0; }
		bool Holds(const Fact& F) const override { return F.Word == Port ? bInPort : Today >= F.Amount; }
		bool IsHere(const Party& Who) const override { return Who.Kind == Sailor && Ashore.count(Who.Id) == 0; }
	};

	Proposal Swap(const AShip& S, Ledger& L, std::int64_t Time, std::int32_t Giver)
	{
		Proposal P;
		P.Time = Time;
		P.Source = L.W.Of("rule");
		P.From = Man(1);
		P.Place = Deck;
		P.Parties = { Man(1), Man(Giver) };
		P.Duties = { { S.StandWatch, Man(Giver), Man(1), 1 } };
		P.Endings = { { { S.Port, { Ship, 0 }, 0 }, L.W.Of("kept") } };
		return P;
	}

	Event At(Ledger& L, const char* Word, std::int64_t Time, std::vector<Party> Who, std::vector<std::int32_t> Causes = {}, std::int32_t Weight = 40)
	{
		Event E;
		E.Time = Time;
		E.Word = L.W.Of(Word);
		E.Who = Who;
		E.Weight = Weight;
		E.Causes = Causes;
		return E;
	}

	void Knowing()
	{
		Ledger L;
		L.CanKnow(Sailor);
		const std::int32_t Fell = L.Happened(At(L, "fell", 10, { Man(1) }));
		Is(Fell == 0 && L.Knows(Man(1), Fell) && !L.Knows(Man(2), Fell), "whoever it happened to knows it, and nobody else");
		Is(!L.Told(Man(2), Man(3), Fell, 11), "nobody tells what they don't know");
		Is(L.Saw(Man(2), Fell, 10) && L.Told(Man(2), Man(3), Fell, 12) && L.Knows(Man(3), Fell)->From == Man(2), "told, and by whom");
		Is(!L.Told(Man(2), Man(3), Fell, 13), "told once");
		Is(!L.Told(Man(3), Man(4), Fell, 11), "not before they knew it");
		L.Gone(Man(3), 20);
		Is(!L.Knows(Man(3), Fell) && !L.Told(Man(2), Man(3), Fell, 21), "the dead learn nothing");
		Is(!L.Saw({ Ship, 0 }, Fell, 21), "a ship can't know things");
	}

	void Causes()
	{
		Ledger L;
		const std::int32_t A = L.Happened(At(L, "storm", 10, { Man(1) }));
		Is(L.Happened(At(L, "fell", 9, { Man(1) }, { A })) == -1, "time doesn't run backwards");
		Is(L.Happened(At(L, "fell", 12, { Man(2) }, { A })) == -1, "a cause must share someone or the place");
		Is(L.Happened(At(L, "fell", 12, { Man(1) }, { 7 })) == -1, "a cause must exist");
		Is(L.Happened(At(L, "fell", 12, { Man(1) }, { A })) == 1, "a good one is taken");
	}

	void Agreements()
	{
		Ledger L;
		L.CanKnow(Sailor);
		AShip S(L);
		const Answer A = L.Propose(Swap(S, L, 100, 2), S);
		Is(A.What == Verdict::Agreed && L.Standing().size() == 1, "a good one is agreed");
		Is(L.Propose(Swap(S, L, 100, 9), S).What == Verdict::SaidNo, "someone may say no");
		Is(L.Propose(Swap(S, L, 100, 8), S).What == Verdict::NotPossible, "nobody agrees who isn't here");
		Proposal Odd = Swap(S, L, 100, 3);
		Odd.Duties[0].Word = L.W.Of("fly");
		Is(L.Propose(Odd, S).Reason == S.NoWord, "the world refuses a word it has no meaning for");
		Odd = Swap(S, L, 100, 3);
		Odd.Duties[0].Amount = -4;
		Is(L.Propose(Odd, S).What == Verdict::NotPossible, "and an amount below zero");
		Odd = Swap(S, L, 100, 3);
		Odd.Endings.clear();
		Is(L.Propose(Odd, S).What == Verdict::NotPossible, "and one with no ending");
		L.DidDuty(A.Agreement, 0, 1);
		L.Check(110, S);
		Is(L.Standing().size() == 1, "it stands until its end");
		S.bInPort = true;
		L.Check(120, S);
		const Event* E = L.Find(L.EventsEver() - 1);
		Is(L.Standing().empty() && E && E->Word == Ended && L.W.Name(E->Detail) == "kept" && E->Amount == 1 && E->Causes[0] == A.Event, "and ends once, as what it was, caused by its making");
		Is(L.Propose(Swap(S, L, 130, 2), S).What == Verdict::NotPossible, "nothing is agreed that is over already");
		S.bInPort = false;
		L.Check(140, S);
		Is(L.Standing().empty(), "an ending undone doesn't bring it back");
	}

	void Partings()
	{
		Ledger L;
		L.CanKnow(Sailor);
		AShip S(L);
		const Answer A = L.Propose(Swap(S, L, 1, 2), S);
		Is(L.Broke(A.Agreement, Man(5), 2, Deck, {}) == -1, "only one of them can go back on it");
		Is(L.Broke(A.Agreement, Man(2), 2, Deck, {}) >= 0 && L.Broke(A.Agreement, Man(2), 2, Deck, {}) == -1, "and only once");
		L.Propose(Swap(S, L, 3, 3), S);
		L.Gone(Man(3), 4);
		Is(L.Standing().empty(), "a death ends it the same moment");
		L.Propose(Swap(S, L, 5, 4), S);
		S.Ashore.insert(4);
		L.Check(6, S);
		Is(L.Standing().empty(), "so does leaving");
	}

	void Shapes()
	{
		// three sailors, watches both ways, two ways to end: no rule here ever makes one, and the ledger needed no change for it
		Ledger L;
		AShip S(L);
		Proposal P = Swap(S, L, 1, 2);
		P.Parties.push_back(Man(3));
		P.Duties = { { S.StandWatch, Man(2), Man(1), 1 }, { S.StandWatch, Man(1), Man(3), 2 }, { S.StandWatch, Man(3), Man(2), 1 } };
		P.Endings.push_back({ { S.Day, { Ship, 0 }, 40 }, L.W.Of("called_off") });
		const Answer A = L.Propose(P, S);
		Is(A.What == Verdict::Agreed, "a shape nobody planned is taken");
		S.Today = 40;
		L.Check(50, S);
		Is(L.W.Name(L.Find(L.EventsEver() - 1)->Detail) == "called_off", "and ends by whichever comes first");
	}

	void Fading()
	{
		Ledger L;
		L.CanKnow(Sailor);
		const std::int32_t Old = L.Happened(At(L, "storm", 1, { Man(1) }));
		const std::int32_t New = L.Happened(At(L, "wreck", 2, { Man(1), Man(2) }, { Old }, 90));
		const std::int32_t Lost = L.Happened(At(L, "sneezed", 3, { Man(3) }));
		L.Gone(Man(3), 4);
		L.Gone(Man(1), 4);
		L.Fade(5);
		Is(!L.Find(Lost) && L.Find(New), "what nobody living knows goes; what someone knows stays");
		Is(L.Find(Old) != nullptr, "and so does what caused it");
		L.Gone(Man(2), 6);
		L.Fade(7);
		Is(L.EventsKept() == 0, "until nobody knows any of it");

		Ledger M;
		M.CanKnow(Sailor);
		M.T.KnowsMost = 3;
		for (std::int32_t I = 0; I < 5; ++I) { M.Happened(At(M, "day", I, { Man(1) }, {}, I == 1 ? 90 : 10)); }
		Is(M.AllKnown(Man(1)).size() == 3 && M.Knows(Man(1), 1) && !M.Knows(Man(1), 0), "a full mind lets the lightest and oldest go");

		Ledger O;
		O.CanKnow(Sailor);
		O.T.KnowsMost = 3;
		const std::int32_t Mine = O.Happened(At(O, "told_no", 1, { Man(2), Man(1) }, {}, 25));
		for (std::int32_t I = 0; I < 6; ++I)
		{
			const std::int32_t News = O.Happened(At(O, "day", 2 + I, { Man(3) }, {}, 40));
			O.Saw(Man(1), News, 2 + I);
		}
		Is(O.Knows(Man(1), Mine), "and what happened to them outlasts news a little heavier than it");
	}

	void Saving()
	{
		Ledger L;
		L.CanKnow(Sailor);
		AShip S(L);
		const std::int32_t E = L.Happened(At(L, "kraken_song", 1, { Man(1) }));   // (a word no build but this one uses)
		L.Saw(Man(2), E, 1);
		L.Propose(Swap(S, L, 2, 2), S);
		const std::string Text = L.Save();
		Ledger M;
		Is(M.Load(Text) && M.Save() == Text && M.Fingerprint() == L.Fingerprint(), "a save loads and saves again the same, strange words and all");
		Is(M.W.Name(M.Find(E)->Word) == "kraken_song", "and the strange word is still there");
		L.Check(3, S);
		M.Check(3, S);
		Is(M.Happened(At(M, "sank", 4, { Man(1) }, { E })) == L.Happened(At(L, "sank", 4, { Man(1) }, { E })) && M.Fingerprint() == L.Fingerprint(), "and goes on the same as if it had never been put away");
		for (const char* Bad : { "", "story_ledger 2\n", "story_ledger 1\nE x\n", "story_ledger 1\nE 1 2 3\n", "story_ledger 1\nK 1:1 5 0 0:-1 1 0\n" }) { Is(!M.Load(Bad) && M.EventsKept() == 0, "anything else is refused whole"); }
		Is(!M.Load(Text.substr(0, Text.size() / 2)), "half a save is refused");
	}

	void SameEveryTime()
	{
		// the order words were first used in must not matter
		Ledger L, M;
		M.W.Of("something_else_first");
		L.CanKnow(Sailor);
		M.CanKnow(Sailor);
		for (Ledger* X : { &L, &M })
		{
			const std::int32_t E = X->Happened(At(*X, "storm", 1, { Man(1), Man(2) }));
			X->Told(Man(1), Man(3), E, 2);
		}
		Is(L.Fingerprint() == M.Fingerprint(), "same events, same fingerprint");
		M.Happened(At(M, "storm", 3, { Man(1) }));
		Is(L.Fingerprint() != M.Fingerprint(), "one more event, another fingerprint");
	}
}

namespace
{
	void Wanting()
	{
		Ledger L;
		L.CanKnow(Sailor);
		AShip S(L);
		const std::int32_t Insult = L.Happened(At(L, "insulted", 1, { Man(2), Man(1) }));
		Want X;
		X.Since = 2;
		X.Word = L.W.Of("get_even");
		X.Source = L.W.Of("rule");
		X.Who = Man(1);
		X.About = Man(2);
		X.Endings = { { { S.Port, { Ship, 0 }, 0 }, L.W.Of("let_it_go") } };
		X.Causes = { Insult };
		const Answer A = L.Intend(X, S);
		Is(A.What == Verdict::Agreed && L.WantOf(Man(1), X.Word, Man(2)) && L.Find(A.Event)->Causes == std::vector<std::int32_t>{ Insult }, "a want stands, and its beginning says what caused it");
		Is(L.Intend(X, S).What == Verdict::NotPossible && L.Wanting().size() == 1, "nobody wants the same thing twice at once");
		Want Y = X;
		Y.Who = Man(9);
		Y.Causes = {};
		Is(L.Intend(Y, S).What == Verdict::SaidNo && L.Wanting().size() == 1, "nobody can be made to want something");
		Y.Who = Man(3);
		Y.Endings[0].When.Word = L.W.Of("moon_falls");
		Is(L.Intend(Y, S).Reason == S.NoWord, "a want the game couldn't tell the end of is refused");
		Y.Endings = X.Endings;
		Y.About = Man(4);
		Y.Causes = { Insult };
		Is(L.Intend(Y, S).What == Verdict::NotPossible, "nor one with a cause that has nothing to do with them");
		const std::string Text = L.Save();
		Ledger M;
		Is(M.Load(Text) && M.Save() == Text && M.Fingerprint() == L.Fingerprint() && M.Wanting().size() == L.Wanting().size(), "wants are saved and loaded the same");
		L.Fade(3);
		Is(L.Find(A.Event) && L.Find(Insult), "what a standing want rests on stays");
		S.bInPort = true;
		L.Check(4, S);
		Is(L.Wanting().empty() && L.Find(L.EventsEver() - 1)->Detail == L.W.Of("let_it_go"), "it ends when its ending holds");

		Ledger G;
		G.CanKnow(Sailor);
		AShip T(G);
		Want Z;
		Z.Since = 1;
		Z.Word = G.W.Of("find_him");
		Z.Source = G.W.Of("rule");
		Z.Who = Man(1);
		Z.About = Man(2);
		Z.Endings = { { { T.Port, { Ship, 0 }, 0 }, G.W.Of("found") } };
		const std::int32_t First = G.Intend(Z, T).Agreement;
		Z.About = Man(3);
		const std::int32_t Second = G.Intend(Z, T).Agreement;
		Is(G.GiveUp(Second, 2, Deck, G.W.Of("gave_up"), {}) >= 0 && G.GiveUp(Second, 2, Deck, G.W.Of("gave_up"), {}) == -1 && G.FindWant(First), "they can give up, once");
		T.Ashore.insert(2);
		G.Gone(Man(2), 3);
		G.Check(3, T);
		Is(G.Wanting().empty() && G.Find(G.EventsEver() - 1)->Detail == G.W.Of("too_late"), "it is too late once the one it was about is gone");

		Ledger H;                              // (a mind that holds three things)
		H.CanKnow(Sailor);
		H.T.KnowsMost = 3;
		AShip U(H);
		Event Small = At(H, "snubbed", 1, { Man(2), Man(1) });
		Small.Weight = 1;
		const std::int32_t Snub = H.Happened(Small);
		Want Q;
		Q.Since = 1;
		Q.Word = H.W.Of("get_even");
		Q.Source = H.W.Of("rule");
		Q.Who = Man(1);
		Q.About = Man(2);
		Q.Endings = { { { U.Port, { Ship, 0 }, 0 }, H.W.Of("let_it_go") } };
		Q.Causes = { Snub };
		H.Intend(Q, U);
		for (std::int32_t I = 0; I < 5; ++I) { H.Happened(At(H, "storm", 2 + I, { Man(1) })); }
		Is(H.Knows(Man(1), Snub), "nobody forgets why they want something while they still want it");
		U.bInPort = true;
		H.CheckWants(9, U);
		Is(H.Wanting().empty(), "wants can be settled without looking at the agreements");
		H.Happened(At(H, "storm", 10, { Man(1) }));
		Is(!H.Knows(Man(1), Snub), "and once it is over, small things are forgotten like any other");

		Ledger K;
		K.CanKnow(Sailor);
		K.T.KnowsMost = 1;
		K.T.WeightTold = -35;
		Event Far = At(K, "sank", 1, { Man(5) });
		Far.Weight = 60;
		Event Near2 = At(K, "sang", 2, { Man(6) });
		Near2.Weight = 40;
		const std::int32_t Heard = K.Happened(Far), Seen = K.Happened(Near2);
		K.Saw(Man(1), Seen, 2);
		K.Told(Man(5), Man(1), Heard, 3);
		Is(K.Knows(Man(1), Seen) && !K.Knows(Man(1), Heard), "with hearsay set lighter, what they saw outlasts what they were told");
	}
}

int main()
{
	Knowing();
	Causes();
	Agreements();
	Partings();
	Shapes();
	Fading();
	Saving();
	SameEveryTime();
	Wanting();
	std::printf("%d of %d ledger checks passed\n", Ran - Failed, Ran);
	return Failed ? 1 : 0;
}
