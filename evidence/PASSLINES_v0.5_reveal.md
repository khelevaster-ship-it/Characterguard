# Tease-then-reveal check: pass lines, written BEFORE the check was counted on any data
AI-made (Claude), 2026-12-24 00:55 UTC. Asked for by the owner (24 Dec 00:45 UTC).

## What it finds
A sentence that holds back its point and drops it at the end like a punchline:
- "What really gave them away was rhythm." (a "what ... was" opener)
- "The real difference is trust." / "The hardest part wasn't the code." (a "the real/hardest/only ... is" opener)
- "The catch? It costs money." (a one-phrase question answered straight away)
People normally say it plainly ("Rhythm gave it away"). People also use this shape ("What we give up is tunnels and water
flowing through them"), so one hit never means AI wrote a text.

Short reveal = three words or fewer after "is"/"was" (and its forms); long = more. Counted separately.

## Data (the same as the v0.3 flags)
acmc/multi_domain_ai_human_text (Hugging Face, CC BY 4.0), English, no attacked rows, texts of 150+ words.
Calibration = `small_train` (the patterns and the flag line are set there only). Test = `test` (7,186 human, 512 recent
chat model, 3,077 older model texts), run once after the code and flag line are frozen. "Recent" = the same list as v0.3.

## Lines (test split, run once)
R1. Reveal rate (hits per 1,000 words). Flag line = the 95th percentile of human texts in calibration. If that is 0 (most
    human texts have none), the flag line becomes "more than 0" only if that flags at most 7% of calibration human texts;
    otherwise the lowest rate that flags at most 5% of them. Pass: human texts flagged at most 7%, recent chat model texts
    flagged at least 20%. The same bar as the "not X, it's Y" flag (H1).
R2. Short against long: reported, no pass line. The owner's guess is that short reveals are the bigger giveaway. Measure:
    how many times as often recent models use each kind, per 1,000 words, against people (test split). The kind with the
    higher ratio is the bigger giveaway.
R3. The bundled Sheridan play (people, 1777): at most 1 character flagged.
R4. All bundled tests still pass; the new tests fail when the check is broken on purpose.

## If it fails
If R1 fails, the result stays in the evidence file and the check stays as a note to the writer only: its flag does not
count toward any "AI habits" verdict (exit code, cast-wide note). Not an AI detector; never tuned against one.
