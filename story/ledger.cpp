// See ledger.h.
#include "ledger.h"

#include <algorithm>
#include <cstdlib>

namespace story
{
#if defined(STORY_BREAKS)
	Break Broken = Break::None;
#endif

	namespace
	{
		using I32 = std::int32_t;
		using I64 = std::int64_t;
		using U64 = std::uint64_t;

		std::size_t Z(I64 V) { return static_cast<std::size_t>(V); }

		U64 Mixed(U64 H, U64 V)
		{
			H ^= V + 0x9e3779b97f4a7c15ull + (H << 6) + (H >> 2);
			H *= 0xff51afd7ed558ccdull;
			return H ^ (H >> 32);
		}
		U64 Mixed(U64 H, I64 V) { return Mixed(H, static_cast<U64>(V)); }
		U64 Mixed(U64 H, I32 V) { return Mixed(H, static_cast<U64>(static_cast<I64>(V))); }
		U64 Mixed(U64 H, const Party& P) { return Mixed(Mixed(H, P.Kind), P.Id); }

		U64 Mixed(U64 H, const Event& E, const Words& W)
		{
			H = Mixed(Mixed(Mixed(H, E.Id), E.Time), W.Code(E.Word));
			H = Mixed(H, E.Place);
			for (const Party& P : E.Who) { H = Mixed(H, P); }
			H = Mixed(Mixed(H, E.Amount), E.Weight);
			for (const I32 C : E.Causes) { H = Mixed(H, C); }
			return Mixed(Mixed(H, E.Agreement), W.Code(E.Detail));
		}
		U64 Mixed(U64 H, const Duty& D, const Words& W) { return Mixed(Mixed(Mixed(Mixed(H, W.Code(D.Word)), D.By), D.To), D.Amount); }
		U64 Mixed(U64 H, const Ending& E, const Words& W)
		{
			return Mixed(Mixed(Mixed(Mixed(H, W.Code(E.When.Word)), E.When.About), E.When.Amount), W.Code(E.Meaning));
		}

		bool Has(const std::vector<Party>& V, const Party& P) { return std::find(V.begin(), V.end(), P) != V.end(); }

		// Plain text: fields between single spaces, lists between commas ("-" when empty)
		std::string Str(I64 V) { return std::to_string(V); }
		std::string Str(const Party& P) { return Str(P.Kind) + ":" + Str(P.Id); }
		template <typename T, typename F>
		std::string List(const std::vector<T>& V, F One)
		{
			std::string S;
			for (const T& X : V) { S += (S.empty() ? "" : ",") + One(X); }
			return S.empty() ? "-" : S;
		}
		std::string Str(const std::vector<Party>& V) { return List(V, [](const Party& P) { return Str(P); }); }
		std::string Str(const std::vector<I32>& V) { return List(V, [](I32 X) { return Str(X); }); }
		std::string Str(const std::vector<I64>& V) { return List(V, [](I64 X) { return Str(X); }); }
		std::string Str(const std::vector<Duty>& V, const Words& W)
		{
			return List(V, [&](const Duty& D) { return W.Name(D.Word) + "/" + Str(D.By) + "/" + Str(D.To) + "/" + Str(D.Amount); });
		}
		std::string Str(const std::vector<Ending>& V, const Words& W)
		{
			return List(V, [&](const Ending& E) { return W.Name(E.When.Word) + "/" + Str(E.When.About) + "/" + Str(E.When.Amount) + "/" + W.Name(E.Meaning); });
		}
		std::string Str(const Event& E, const Words& W)
		{
			return Str(E.Id) + " " + Str(E.Time) + " " + W.Name(E.Word) + " " + W.Name(E.Detail) + " " + Str(E.Place) + " " + Str(E.Weight) + " " + Str(E.Amount) + " "
				+ Str(E.Agreement) + " " + Str(E.Who) + " " + Str(E.Causes);
		}

		std::vector<std::string> Cut(const std::string& S, char At)
		{
			std::vector<std::string> Out;
			std::size_t From = 0;
			for (std::size_t To = S.find(At); To != std::string::npos; To = S.find(At, From))
			{
				Out.push_back(S.substr(From, To - From));
				From = To + 1;
			}
			Out.push_back(S.substr(From));
			return Out;
		}

		/** Reads the plain text back; bBad is set, and stays set, on anything that isn't it. */
		struct Reader
		{
			Words& W;
			bool bBad = false;
			I64 Num(const std::string& S)
			{
				const std::size_t From = !S.empty() && S[0] == '-' ? 1 : 0;
				const bool bDigits = S.size() > From && S.size() < 20 && S.find_first_not_of("0123456789", From) == std::string::npos;
				bBad = bBad || !bDigits;
				return bDigits ? static_cast<I64>(std::strtoll(S.c_str(), nullptr, 10)) : 0;
			}
			I32 Small(const std::string& S)
			{
				const I64 V = Num(S);
				bBad = bBad || V > INT32_MAX || V < INT32_MIN;
				return bBad ? 0 : static_cast<I32>(V);
			}
			I32 Word(const std::string& S)
			{
				bBad = bBad || S.empty();
				return S == "." ? -1 : W.Of(S);
			}
			Party Who(const std::string& S)
			{
				const std::vector<std::string> F = Cut(S, ':');
				bBad = bBad || F.size() != 2;
				return bBad ? Party() : Party{ Small(F[0]), Small(F[1]) };
			}
			template <typename T, typename F>
			std::vector<T> Many(const std::string& S, F One)
			{
				std::vector<T> Out;
				if (S == "-") { return Out; }
				for (const std::string& X : Cut(S, ',')) { Out.push_back(One(X)); }
				return Out;
			}
			std::vector<Party> Parties(const std::string& S) { return Many<Party>(S, [&](const std::string& X) { return Who(X); }); }
			std::vector<I32> Smalls(const std::string& S) { return Many<I32>(S, [&](const std::string& X) { return Small(X); }); }
			std::vector<I64> Nums(const std::string& S) { return Many<I64>(S, [&](const std::string& X) { return Num(X); }); }
			std::vector<Duty> Duties(const std::string& S)
			{
				return Many<Duty>(S, [&](const std::string& X) {
					const std::vector<std::string> F = Cut(X, '/');
					bBad = bBad || F.size() != 4;
					return bBad ? Duty() : Duty{ Word(F[0]), Who(F[1]), Who(F[2]), Num(F[3]) };
				});
			}
			std::vector<Ending> Endings(const std::string& S)
			{
				return Many<Ending>(S, [&](const std::string& X) {
					const std::vector<std::string> F = Cut(X, '/');
					bBad = bBad || F.size() != 4;
					return bBad ? Ending() : Ending{ Fact{ Word(F[0]), Who(F[1]), Num(F[2]) }, Word(F[3]) };
				});
			}
		};
	}

	// Words ---------------------------------------------------------------------------------------------------------------------

	std::int32_t Words::Of(const std::string& Word)
	{
		std::string Clean = Word.empty() ? "_" : Word;
		for (char& C : Clean)
		{
			const bool bOk = (C >= 'a' && C <= 'z') || (C >= 'A' && C <= 'Z') || (C >= '0' && C <= '9') || C == '_';
			C = bOk ? C : '_';
		}
		const std::int32_t Old = Find(Clean);
		if (Old >= 0) { return Old; }
		U64 H = 0xcbf29ce484222325ull;
		for (const char C : Clean) { H = (H ^ static_cast<unsigned char>(C)) * 0x100000001b3ull; }
		const std::int32_t New = Count();
		List.push_back(Clean);
		Codes.push_back(H);
		ByWord[Clean] = New;
		return New;
	}
	std::int32_t Words::Find(const std::string& Word) const
	{
		const auto At = ByWord.find(Word);
		return At == ByWord.end() ? -1 : At->second;
	}
	const std::string& Words::Name(std::int32_t Number) const
	{
		static const std::string None = ".";
		return Number >= 0 && Number < Count() ? List[Z(Number)] : None;
	}
	std::uint64_t Words::Code(std::int32_t Number) const { return Number >= 0 && Number < Count() ? Codes[Z(Number)] : 0; }

	// What happened -------------------------------------------------------------------------------------------------------------

	Ledger::Ledger()
	{
		static const char* const Names[OwnCount] = { "asked", "said_no", "agreed", "ended", "broke_word", "party_gone" };
		for (const char* N : Names) { W.Of(N); }
		OwnWords();
	}
	void Ledger::OwnWords()
	{
		NoShape = W.Of("bad_shape");
		NoCause = W.Of("bad_cause");
		NoOne = W.Of("someone_not_here");
		OverAlready = W.Of("over_already");
		NWanted = W.Of("wanted");
		NWantEnded = W.Of("want_ended");
		NWantAlready = W.Of("wants_it_already");
		NWanterGone = W.Of("they_were_gone");
		NTooLate = W.Of("too_late");
	}

	const Event* Ledger::Find(std::int32_t Id) const
	{
		const auto At = std::lower_bound(Events.begin(), Events.end(), Id, [](const Event& E, I32 V) { return E.Id < V; });
		return At != Events.end() && At->Id == Id ? &*At : nullptr;
	}

	bool Ledger::CanCause(std::int32_t Cause, const std::vector<Party>& Who, const Party& Place, std::int64_t Time) const
	{
		const Event* C = Find(Cause);
		if (!C || C->Time > Time) { return false; }
		if (Place.IsSet() && C->Place == Place) { return true; }
		return std::any_of(C->Who.begin(), C->Who.end(), [&](const Party& P) { return Has(Who, P); });
	}

	std::int32_t Ledger::Happened(Event E)
	{
		if (E.Time < Last || E.Causes.size() > Z(T.CausesMost)) { return -1; }
		std::sort(E.Causes.begin(), E.Causes.end());
		E.Causes.erase(std::unique(E.Causes.begin(), E.Causes.end()), E.Causes.end());
		for (const I32 C : E.Causes)
		{
			if (!CanCause(C, E.Who, E.Place, E.Time)) { return -1; }
		}
		E.Id = NextEvent++;
		if (IsBroken(Break::CauseAfter) && E.Id % 97 == 96) { E.Causes.push_back(E.Id + 1); }
		if (IsBroken(Break::CauseUnconnected) && E.Id % 97 == 96)
		{
			for (const Event& O : Events)
			{
				if (!CanCause(O.Id, E.Who, E.Place, E.Time)) { E.Causes.push_back(O.Id); break; }
			}
		}
		Last = E.Time;
		Stream = Mixed(Stream, E, W);
		if (Raw) { Raw->Line("E " + Str(E, W)); }
		Events.push_back(E);
		Known K;
		K.Event = E.Id;
		K.Time = E.Time;
		K.Weight = E.Weight;
		for (const Party& P : E.Who) { Learn(P, K); }
		return E.Id;
	}

	bool Ledger::IsKnower(const Party& Who) const { return Who.IsSet() && std::find(Knowers.begin(), Knowers.end(), Who.Kind) != Knowers.end(); }

	bool Ledger::Learn(const Party& Who, const Known& K)
	{
		const bool bLeft = std::binary_search(Left.begin(), Left.end(), Who) && !IsBroken(Break::ToldAfterDeath);
		if (!IsKnower(Who) || bLeft) { return false; }
		std::vector<Known>& Mind = Minds[Who];
		const auto At = std::lower_bound(Mind.begin(), Mind.end(), K.Event, [](const Known& X, I32 V) { return X.Event < V; });
		if (At != Mind.end() && At->Event == K.Event) { return false; }
		Mind.insert(At, K);
		Stream = Mixed(Mixed(Mixed(Mixed(Stream, Who), K.Event), static_cast<I32>(K.By)), K.From);
		if (Raw) { Raw->Line("K " + Str(K.Time) + " " + Str(Who) + " " + Str(K.Event) + " " + (K.By == How::TookPart ? "part" : (K.By == How::Saw ? "saw" : "told")) + " " + Str(K.From)); }
		if (Mind.size() > Z(T.KnowsMost))
		{
			// (the lightest goes, then the oldest, and what happened to them outweighs news; never what a standing agreement of theirs rests on)
			const auto Heavy = [this](const Known& X) { return X.Weight + (X.By == How::TookPart ? T.WeightOwn : (X.By == How::Told ? T.WeightTold : 0)); };
			std::size_t Go = Mind.size();
			for (std::size_t I = 0; I < Mind.size(); ++I)
			{
				if ((Go == Mind.size() || Heavy(Mind[I]) < Heavy(Mind[Go])) && !RestsOn(Mind[I].Event)) { Go = I; }
			}
			if (Go < Mind.size())
			{
				Stream = Mixed(Stream, Mind[Go].Event);
				if (Raw) { Raw->Line("O " + Str(K.Time) + " " + Str(Who) + " " + Str(Mind[Go].Event)); }
				Mind.erase(Mind.begin() + static_cast<std::ptrdiff_t>(Go));
			}
		}
		return true;
	}

	bool Ledger::Saw(const Party& Who, std::int32_t Id, std::int64_t Time)
	{
		const Event* E = Find(Id);
		if (!E || Time < E->Time) { return false; }
		Known K;
		K.Event = Id;
		K.By = How::Saw;
		K.Time = Time;
		K.Weight = E->Weight;
		return Learn(Who, K);
	}

	bool Ledger::Told(const Party& From, const Party& To, std::int32_t Id, std::int64_t Time)
	{
		const Event* E = Find(Id);
		const Known* Has1 = Knows(From, Id);
		if (!E || Time < E->Time || From == To) { return false; }
		if ((!Has1 || Has1->Time > Time) && !IsBroken(Break::TellerDidNotKnow)) { return false; }
		Known K;
		K.Event = Id;
		K.By = How::Told;
		K.From = From;
		K.Time = Time;
		K.Version = Has1 ? Has1->Version : 0;
		K.Weight = E->Weight;
		return Learn(To, K);
	}

	void Ledger::Gone(const Party& Who, std::int64_t Time, std::int32_t Cause)
	{
		const auto At = std::lower_bound(Left.begin(), Left.end(), Who);
		if (At != Left.end() && *At == Who) { return; }
		Left.insert(At, Who);
		Stream = Mixed(Stream, Who);
		if (Raw) { Raw->Line("G " + Str(Time) + " " + Str(Who)); }
		Minds.erase(Who);
		for (std::size_t I = 0; I < Agreements.size() && !IsBroken(Break::LeftOpen);)
		{
			const Agreement& A = Agreements[I];
			const bool bIn = Has(A.Parties, Who) || std::any_of(A.Duties.begin(), A.Duties.end(), [&](const Duty& D) { return D.By == Who || D.To == Who; });
			if (bIn) { End(I, Time, PartyGone, -1, Who, Party(), Cause >= 0 ? std::vector<I32>{ Cause } : std::vector<I32>()); }
			else { ++I; }
		}
	}

	// Who knows what ------------------------------------------------------------------------------------------------------------

	const std::vector<Known>& Ledger::AllKnown(const Party& Who) const
	{
		static const std::vector<Known> Nothing;
		const auto At = Minds.find(Who);
		return At == Minds.end() ? Nothing : At->second;
	}
	const Known* Ledger::Knows(const Party& Who, std::int32_t Id) const
	{
		const std::vector<Known>& Mind = AllKnown(Who);
		const auto At = std::lower_bound(Mind.begin(), Mind.end(), Id, [](const Known& X, I32 V) { return X.Event < V; });
		return At != Mind.end() && At->Event == Id ? &*At : nullptr;
	}

	// Agreements ----------------------------------------------------------------------------------------------------------------

	const Agreement* Ledger::FindAgreement(std::int32_t Id) const
	{
		const auto At = std::lower_bound(Agreements.begin(), Agreements.end(), Id, [](const Agreement& A, I32 V) { return A.Id < V; });
		return At != Agreements.end() && At->Id == Id ? &*At : nullptr;
	}
	bool Ledger::RestsOn(std::int32_t Id) const
	{
		return std::any_of(Agreements.begin(), Agreements.end(), [&](const Agreement& A) { return A.MadeBy == Id; })
			|| std::any_of(Wants.begin(), Wants.end(), [&](const Want& X) { return X.MadeBy == Id || std::find(X.Causes.begin(), X.Causes.end(), Id) != X.Causes.end(); });   // (nobody forgets why they want something while they still want it)
	}

	/** 0 when it could be an agreement at all, before the world is asked what it thinks of it. */
	std::int32_t Ledger::WrongShape(const Proposal& P, const Judge& Game) const
	{
		const bool bCounts = P.Parties.size() >= 2 && P.Parties.size() <= Z(T.PartiesMost) && !P.Duties.empty() && P.Duties.size() <= Z(T.DutiesMost)
			&& !P.Endings.empty() && P.Endings.size() <= Z(T.EndingsMost) && P.Causes.size() < Z(T.CausesMost) && Has(P.Parties, P.From) && P.Time >= Last;
		if (!bCounts) { return NoShape; }
		for (std::size_t I = 0; I < P.Parties.size(); ++I)
		{
			if (std::count(P.Parties.begin(), P.Parties.end(), P.Parties[I]) > 1) { return NoShape; }
			if (!Game.IsHere(P.Parties[I])) { return NoOne; }
		}
		for (const Duty& D : P.Duties)
		{
			if (!Has(P.Parties, D.By) || D.By == D.To || D.Amount < 0) { return NoShape; }
			if (!Game.IsHere(D.To)) { return NoOne; }
		}
		for (const I32 C : P.Causes)
		{
			if (!CanCause(C, P.Parties, P.Place, P.Time)) { return NoCause; }
		}
		return 0;
	}

	void Ledger::SayProposal(const Proposal& P, const Answer& A)
	{
		static const char* const Names[] = { "not_possible", "said_no", "agreed" };
		Stream = Mixed(Mixed(Stream, P.Id), P.Time);
		Stream = Mixed(Stream, P.From);
		for (const Party& X : P.Parties) { Stream = Mixed(Stream, X); }
		for (const Duty& D : P.Duties) { Stream = Mixed(Stream, D, W); }
		for (const Ending& E : P.Endings) { Stream = Mixed(Stream, E, W); }
		Stream = Mixed(Mixed(Stream, static_cast<I32>(A.What)), W.Code(A.Reason));
		if (Raw)
		{
			Raw->Line("P " + Str(P.Id) + " " + Str(P.Time) + " " + W.Name(P.Source) + " " + Str(P.From) + " " + Str(P.Place) + " " + Str(P.Parties) + " " + Str(P.Duties, W) + " "
				+ Str(P.Endings, W) + " " + Str(P.Causes) + " " + Names[static_cast<std::size_t>(A.What)] + " " + (A.What == Verdict::Agreed ? "." : W.Name(A.Reason)) + " " + Str(A.By) + " " + Str(A.Agreement));
		}
	}

	Answer Ledger::Refused(const Proposal& P, Verdict What, std::int32_t Reason, const Party& By)
	{
		Answer A;
		A.What = What;
		A.Reason = Reason;
		A.By = By;
		SayProposal(P, A);
		if (What == Verdict::SaidNo)
		{
			Event E;
			E.Time = P.Time;
			E.Word = SaidNo;
			E.Detail = Reason;
			E.Place = P.Place;
			E.Who = { By, P.From };
			E.Weight = T.WeightSaidNo;
			for (const I32 C : P.Causes)
			{
				if (CanCause(C, E.Who, E.Place, E.Time)) { E.Causes.push_back(C); }
			}
			A.Event = Happened(E);
		}
		return A;
	}

	Answer Ledger::Propose(Proposal P, const Judge& Game)
	{
		P.Id = NextProposal++;
		const I32 Shape = WrongShape(P, Game);
		if (Shape) { return Refused(P, Verdict::NotPossible, Shape, Party()); }
		const I32 Why = Game.WhyNot(P, *this);
		if (Why) { return Refused(P, Verdict::NotPossible, Why, Party()); }
		// (asked last of the world's questions, once every word is known to be one it can check)
		if (std::any_of(P.Endings.begin(), P.Endings.end(), [&](const Ending& E) { return Game.Holds(E.When); })) { return Refused(P, Verdict::NotPossible, OverAlready, Party()); }
		for (const Party& Who : P.Parties)
		{
			const I32 No = Who == P.From ? 0 : Game.SaysNo(Who, P, *this);
			if (No) { return Refused(P, Verdict::SaidNo, No, Who); }
		}
		Answer A;
		A.What = Verdict::Agreed;
		A.Agreement = NextAgreement++;
		SayProposal(P, A);
		Event E;
		E.Time = P.Time;
		E.Word = Agreed;
		E.Detail = P.Duties[0].Word;
		E.Place = P.Place;
		E.Who = P.Parties;
		E.Weight = T.WeightAgreed;
		E.Causes = P.Causes;
		E.Agreement = A.Agreement;
		A.Event = Happened(E);
		Agreement G;
		G.Id = A.Agreement;
		G.Source = P.Source;
		G.Since = P.Time;
		G.Parties = P.Parties;
		G.Duties = P.Duties;
		G.Endings = P.Endings;
		G.MadeBy = A.Event;
		G.Done.assign(P.Duties.size(), 0);
		G.Times.assign(P.Duties.size(), 0);
		Agreements.push_back(G);
		return A;
	}

	std::int32_t Ledger::End(std::size_t At, std::int64_t Time, std::int32_t Word, std::int32_t Meaning, const Party& First, const Party& Place, const std::vector<std::int32_t>& Causes)
	{
		const Agreement A = Agreements[At];
		Agreements.erase(Agreements.begin() + static_cast<std::ptrdiff_t>(At));
		Event E;
		E.Time = Time;
		E.Word = Word;
		E.Detail = Meaning;
		E.Place = Place;
		E.Weight = Word == BrokeWord ? T.WeightBroke : T.WeightEnded;
		E.Agreement = A.Id;
		if (First.IsSet()) { E.Who.push_back(First); }
		for (const Party& P : A.Parties)
		{
			if (P != First) { E.Who.push_back(P); }
		}
		for (const I64 D : A.Done) { E.Amount += D; }
		E.Causes.push_back(A.MadeBy);
		for (const I32 C : Causes)
		{
			if (CanCause(C, E.Who, E.Place, E.Time)) { E.Causes.push_back(C); }
		}
		const I32 Id = Happened(E);
		const std::string L = "X " + Str(A.Id) + " " + Str(Time) + " " + W.Name(Word) + " " + W.Name(Meaning) + " " + Str(Id) + " " + Str(A.Done) + " " + Str(A.Times);
		if (Raw) { Raw->Line(L); }
		if (Raw && IsBroken(Break::ClosedTwice) && A.Id % 7 == 3) { Raw->Line(L); }
		return Id;
	}

	void Ledger::Check(std::int64_t Time, const Judge& Game)
	{
		for (std::size_t I = 0; I < Agreements.size();)
		{
			const Agreement& A = Agreements[I];
			Party Missing;
			for (const Party& P : A.Parties) { Missing = !Missing.IsSet() && !Game.IsHere(P) ? P : Missing; }
			for (const Duty& D : A.Duties) { Missing = !Missing.IsSet() && !Game.IsHere(D.To) ? D.To : Missing; }
			if (Missing.IsSet() && !IsBroken(Break::LeftOpen))
			{
				End(I, Time, PartyGone, -1, Missing, Party(), {});
				continue;
			}
			const auto Over = std::find_if(A.Endings.begin(), A.Endings.end(), [&](const Ending& E) { return Game.Holds(E.When); });
			if (Over == A.Endings.end())
			{
				++I;
				continue;
			}
			const I32 Behind = Game.EventBehind(Over->When);
			const Event* B = Behind >= 0 ? Find(Behind) : nullptr;
			const Party Place = B ? B->Place : Party();   // (where the word was met)
			End(I, Time, Ended, Over->Meaning, Party(), Place, B ? std::vector<I32>{ Behind } : std::vector<I32>());
		}
		CheckWants(Time, Game);
	}

	void Ledger::CheckWants(std::int64_t Time, const Judge& Game)
	{
		for (std::size_t I = 0; I < Wants.size();)
		{
			const Want& X = Wants[I];
			const bool bGone = !Game.IsHere(X.Who), bLate = X.About.IsSet() && !Game.IsHere(X.About);
			const auto Over = std::find_if(X.Endings.begin(), X.Endings.end(), [&](const Ending& E) { return Game.Holds(E.When); });
			if (!bGone && !bLate && Over == X.Endings.end())
			{
				++I;
				continue;
			}
			const I32 Behind = bGone || bLate ? -1 : Game.EventBehind(Over->When);
			const Event* B = Behind >= 0 ? Find(Behind) : nullptr;
			const Party Place = B ? B->Place : Party();
			EndWant(I, Time, Place, bGone ? NWanterGone : (bLate ? NTooLate : Over->Meaning), B ? std::vector<I32>{ Behind } : std::vector<I32>());
		}
	}

	void Ledger::DidDuty(std::int32_t Id, std::size_t Duty, std::int64_t Amount)
	{
		const Agreement* F = FindAgreement(Id);
		if (!F || Duty >= F->Done.size()) { return; }
		Agreement& A = Agreements[static_cast<std::size_t>(F - Agreements.data())];
		A.Done[Duty] += Amount;
		++A.Times[Duty];
		Stream = Mixed(Mixed(Stream, Id), Amount);
	}

	std::int32_t Ledger::Broke(std::int32_t Id, const Party& Who, std::int64_t Time, const Party& Place, const std::vector<std::int32_t>& Causes)
	{
		const Agreement* A = FindAgreement(Id);
		if (!A || !Has(A->Parties, Who)) { return -1; }
		return End(static_cast<std::size_t>(A - Agreements.data()), Time, BrokeWord, -1, Who, Place, Causes);
	}

	std::int32_t Ledger::CannotGoOn(std::int32_t Id, const Party& Who, std::int64_t Time, std::int32_t Cause)
	{
		const Agreement* A = FindAgreement(Id);
		if (!A) { return -1; }
		return End(static_cast<std::size_t>(A - Agreements.data()), Time, PartyGone, -1, Who, Party(), Cause >= 0 ? std::vector<I32>{ Cause } : std::vector<I32>());
	}

	// Wants ---------------------------------------------------------------------------------------------------------------------

	const Want* Ledger::FindWant(std::int32_t Id) const
	{
		const auto At = std::lower_bound(Wants.begin(), Wants.end(), Id, [](const Want& X, I32 V) { return X.Id < V; });
		return At != Wants.end() && At->Id == Id ? &*At : nullptr;
	}
	const Want* Ledger::WantOf(const Party& Who, std::int32_t Word, const Party& About) const
	{
		const auto At = std::find_if(Wants.begin(), Wants.end(), [&](const Want& X) { return X.Who == Who && X.Word == Word && X.About == About; });
		return At != Wants.end() ? &*At : nullptr;
	}

	Answer Ledger::SayWant(const Want& P, Answer A)
	{
		Stream = Mixed(Mixed(Mixed(Mixed(Mixed(Stream, P.Id), P.Since), P.Who), P.About), W.Code(P.Word));
		for (const Ending& E : P.Endings) { Stream = Mixed(Stream, E, W); }
		Stream = Mixed(Mixed(Stream, static_cast<I32>(A.What)), W.Code(A.Reason));
		if (Raw)
		{
			Raw->Line("Q " + Str(P.Id) + " " + Str(P.Since) + " " + W.Name(P.Source) + " " + W.Name(P.Word) + " " + Str(P.Who) + " " + Str(P.About) + " " + Str(P.Endings, W) + " " + Str(P.Causes) + " "
				+ (A.What == Verdict::Agreed ? "wanted ." : (A.What == Verdict::SaidNo ? "does_not_want " : "not_possible ") + W.Name(A.Reason)) + " " + Str(NextEvent));
		}
		return A;
	}

	Answer Ledger::Intend(Want P, const Judge& Game)
	{
		P.Id = NextWant++;
		std::vector<Party> Who = { P.Who };
		if (P.About.IsSet() && P.About != P.Who) { Who.push_back(P.About); }
		const bool bShape = P.Who.IsSet() && !P.Endings.empty() && P.Endings.size() <= Z(T.EndingsMost) && P.Causes.size() <= Z(T.CausesMost) && P.Since >= Last;
		const bool bCauses = std::all_of(P.Causes.begin(), P.Causes.end(), [&](I32 C) { return CanCause(C, Who, P.Place, P.Since); });
		Answer A;
		A.Reason = !bShape ? NoShape : (!bCauses ? NoCause : (!Game.IsHere(P.Who) || (P.About.IsSet() && !Game.IsHere(P.About)) ? NoOne : (WantOf(P.Who, P.Word, P.About) ? NWantAlready : Game.WhyNotWant(P, *this))));
		if (!A.Reason && std::any_of(P.Endings.begin(), P.Endings.end(), [&](const Ending& E) { return Game.Holds(E.When); })) { A.Reason = OverAlready; }
		if (A.Reason) { return SayWant(P, A); }
		A.Reason = Game.WontWant(P, *this);
		A.What = A.Reason ? Verdict::SaidNo : Verdict::Agreed;
		A.By = P.Who;
		if (A.Reason) { return SayWant(P, A); }
		A.Agreement = P.Id;
		SayWant(P, A);
		Event E;
		E.Time = P.Since;
		E.Word = NWanted;
		E.Detail = P.Word;
		E.Place = P.Place;
		E.Who = Who;
		E.Weight = T.WeightWanted;
		E.Causes = P.Causes;
		A.Event = P.MadeBy = Happened(E);
		Wants.push_back(P);
		return A;
	}

	std::int32_t Ledger::EndWant(std::size_t At, std::int64_t Time, const Party& Place, std::int32_t Meaning, const std::vector<std::int32_t>& Causes)
	{
		const Want X = Wants[At];
		Wants.erase(Wants.begin() + static_cast<std::ptrdiff_t>(At));
		Event E;
		E.Time = Time;
		E.Word = NWantEnded;
		E.Detail = Meaning;
		E.Place = Place;
		E.Who = { X.Who };
		if (X.About.IsSet() && X.About != X.Who) { E.Who.push_back(X.About); }
		E.Weight = T.WeightWantEnded;
		E.Causes = { X.MadeBy };
		for (const I32 C : Causes)
		{
			if (C != X.MadeBy && E.Causes.size() < Z(T.CausesMost) && CanCause(C, E.Who, E.Place, E.Time)) { E.Causes.push_back(C); }
		}
		const I32 Id = Happened(E);
		if (Raw) { Raw->Line("Y " + Str(X.Id) + " " + Str(Time) + " " + W.Name(Meaning) + " " + Str(Id)); }
		return Id;
	}

	std::int32_t Ledger::GiveUp(std::int32_t Id, std::int64_t Time, const Party& Place, std::int32_t Meaning, const std::vector<std::int32_t>& Causes)
	{
		const Want* X = FindWant(Id);
		return X ? EndWant(static_cast<std::size_t>(X - Wants.data()), Time, Place, Meaning, Causes) : -1;
	}

	// Keeping -------------------------------------------------------------------------------------------------------------------

	std::int32_t Ledger::Fade(std::int64_t Time)
	{
		std::vector<std::uint8_t> Keep(Events.size(), 0);
		const auto Mark = [&](I32 Id) {
			const Event* E = Find(Id);
			if (E) { Keep[static_cast<std::size_t>(E - Events.data())] = 1; }
		};
		for (const auto& M : Minds)
		{
			for (const Known& K : M.second)
			{
				if (!(IsBroken(Break::FadesTooSoon) && K.Event % 29 == 7)) { Mark(K.Event); }
			}
		}
		for (const Agreement& A : Agreements) { Mark(A.MadeBy); }
		for (const Want& X : Wants) { Mark(X.MadeBy); }
		for (std::size_t I = Events.size(); I-- > 0;)
		{
			if (Keep[I]) { for (const I32 C : Events[I].Causes) { Mark(C); } }   // (causes are always earlier: one pass back reaches them all)
		}
		std::size_t To = 0;
		std::int32_t Went = 0;
		for (std::size_t I = 0; I < Events.size(); ++I)
		{
			if (Keep[I])
			{
				if (To != I) { Events[To] = std::move(Events[I]); }
				++To;
				continue;
			}
			++Went;
			Stream = Mixed(Stream, Events[I].Id);
			if (Raw) { Raw->Line("U " + Str(Time) + " " + Str(Events[I].Id)); }
		}
		Events.erase(Events.begin() + static_cast<std::ptrdiff_t>(To), Events.end());
		Faded += Went;
		return Went;
	}

	std::uint64_t Ledger::Fingerprint() const
	{
		U64 H = Mixed(Stream, NextEvent);
		for (const Event& E : Events) { H = Mixed(H, E, W); }
		for (const auto& M : Minds)
		{
			H = Mixed(H, M.first);
			for (const Known& K : M.second) { H = Mixed(Mixed(Mixed(Mixed(Mixed(H, K.Event), static_cast<I32>(K.By)), K.From), K.Time), K.Version); }
		}
		for (const Agreement& A : Agreements)
		{
			H = Mixed(Mixed(Mixed(H, A.Id), A.Since), A.MadeBy);
			for (const I64 D : A.Done) { H = Mixed(H, D); }
		}
		for (const Want& X : Wants) { H = Mixed(Mixed(Mixed(Mixed(Mixed(H, X.Id), X.Who), X.About), X.Since), X.MadeBy); }
		return H;
	}

	std::string Ledger::Save() const
	{
		std::string S = "story_ledger 1\n";
		S += "N " + Str(NextEvent) + " " + Str(NextProposal) + " " + Str(NextAgreement) + " " + Str(Faded) + " " + Str(Last == INT64_MIN ? -1 : Last) + " "
			+ Str(static_cast<I64>(Stream >> 32)) + " " + Str(static_cast<I64>(Stream & 0xffffffffull)) + "\n";
		for (I32 I = 0; I < W.Count(); ++I) { S += "W " + W.Name(I) + "\n"; }
		S += "C " + Str(Knowers) + "\nL " + Str(Left) + "\n";
		for (const Event& E : Events) { S += "E " + Str(E, W) + "\n"; }
		for (const auto& M : Minds)
		{
			for (const Known& K : M.second)
			{
				S += "K " + Str(M.first) + " " + Str(K.Event) + " " + Str(static_cast<I32>(K.By)) + " " + Str(K.From) + " " + Str(K.Time) + " " + Str(K.Version) + "\n";
			}
		}
		for (const Agreement& A : Agreements)
		{
			S += "A " + Str(A.Id) + " " + W.Name(A.Source) + " " + Str(A.Since) + " " + Str(A.MadeBy) + " " + Str(A.Parties) + " " + Str(A.Duties, W) + " " + Str(A.Endings, W) + " "
				+ Str(A.Done) + " " + Str(A.Times) + "\n";
		}
		if (NextWant) { S += "M " + Str(NextWant) + "\n"; }   // (a ledger nobody has wanted anything in saves as it did before there were wants)
		for (const Want& X : Wants)
		{
			S += "I " + Str(X.Id) + " " + W.Name(X.Source) + " " + W.Name(X.Word) + " " + Str(X.Who) + " " + Str(X.About) + " " + Str(X.Place) + " " + Str(X.Since) + " " + Str(X.MadeBy) + " "
				+ Str(X.Endings, W) + " " + Str(X.Causes) + "\n";
		}
		return S;
	}

	bool Ledger::Load(const std::string& Text)
	{
		Ledger N;
		N.T = T;
		N.Raw = Raw;
		N.W = Words();
		Reader R{ N.W };
		const std::vector<std::string> Lines = Cut(Text, '\n');
		bool bOk = Lines.size() > 1 && Lines[0] == "story_ledger 1" && Lines.back().empty();
		for (std::size_t I = 1; bOk && I + 1 < Lines.size(); ++I)
		{
			const std::vector<std::string> F = Cut(Lines[I], ' ');
			const std::string& K = F[0];
			if (K == "N" && F.size() == 8)
			{
				N.NextEvent = R.Small(F[1]);
				N.NextProposal = R.Small(F[2]);
				N.NextAgreement = R.Small(F[3]);
				N.Faded = R.Small(F[4]);
				N.Last = N.NextEvent ? R.Num(F[5]) : INT64_MIN;
				N.Stream = (static_cast<U64>(R.Num(F[6])) << 32) | static_cast<U64>(R.Num(F[7]));
			}
			else if (K == "W" && F.size() == 2) { R.Word(F[1]); }
			else if (K == "C" && F.size() == 2) { N.Knowers = R.Smalls(F[1]); }
			else if (K == "L" && F.size() == 2) { N.Left = R.Parties(F[1]); }
			else if (K == "E" && F.size() == 11)
			{
				Event E;
				E.Id = R.Small(F[1]);
				E.Time = R.Num(F[2]);
				E.Word = R.Word(F[3]);
				E.Detail = R.Word(F[4]);
				E.Place = R.Who(F[5]);
				E.Weight = R.Small(F[6]);
				E.Amount = R.Num(F[7]);
				E.Agreement = R.Small(F[8]);
				E.Who = R.Parties(F[9]);
				E.Causes = R.Smalls(F[10]);
				bOk = N.Events.empty() || N.Events.back().Id < E.Id;
				N.Events.push_back(E);
			}
			else if (K == "K" && F.size() == 7)
			{
				Known Kn;
				Kn.Event = R.Small(F[2]);
				Kn.By = static_cast<How>(R.Small(F[3]));
				Kn.From = R.Who(F[4]);
				Kn.Time = R.Num(F[5]);
				Kn.Version = R.Small(F[6]);
				const Event* E = N.Find(Kn.Event);
				bOk = E != nullptr;
				Kn.Weight = E ? E->Weight : 0;
				N.Minds[R.Who(F[1])].push_back(Kn);
			}
			else if (K == "A" && F.size() == 10)
			{
				Agreement A;
				A.Id = R.Small(F[1]);
				A.Source = R.Word(F[2]);
				A.Since = R.Num(F[3]);
				A.MadeBy = R.Small(F[4]);
				A.Parties = R.Parties(F[5]);
				A.Duties = R.Duties(F[6]);
				A.Endings = R.Endings(F[7]);
				A.Done = R.Nums(F[8]);
				for (const I64 V : R.Nums(F[9])) { A.Times.push_back(static_cast<I32>(V)); }
				bOk = A.Done.size() == A.Duties.size() && A.Times.size() == A.Duties.size();
				N.Agreements.push_back(A);
			}
			else if (K == "M" && F.size() == 2) { N.NextWant = R.Small(F[1]); }
			else if (K == "I" && F.size() == 11)
			{
				Want X;
				X.Id = R.Small(F[1]);
				X.Source = R.Word(F[2]);
				X.Word = R.Word(F[3]);
				X.Who = R.Who(F[4]);
				X.About = R.Who(F[5]);
				X.Place = R.Who(F[6]);
				X.Since = R.Num(F[7]);
				X.MadeBy = R.Small(F[8]);
				X.Endings = R.Endings(F[9]);
				X.Causes = R.Smalls(F[10]);
				bOk = X.Id < N.NextWant && N.Find(X.MadeBy) != nullptr;
				N.Wants.push_back(X);
			}
			else { bOk = false; }
			bOk = bOk && !R.bBad;
		}
		bOk = bOk && N.W.Count() >= OwnCount && N.W.Name(PartyGone) == "party_gone";
		if (!bOk) { N = Ledger(); N.T = T; N.Raw = Raw; }
		N.OwnWords();
		*this = N;
		return bOk;
	}
}
