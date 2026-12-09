# Handoff experiment 3: write-up

*Run: 16 November 2026, on Rob's Mac, through OpenRouter. Script: handoff\_pilot\_v5.py with \--convention full. Follows [handoff experiment 1](2026-11-16_handoff_experiment_1.md) and [handoff experiment 2](2026-11-16_handoff_experiment_2.md); predictions were recorded in the experiment 2 write-up before the run.*

## Summary

One sentence of agreed defaults, plus three facts that must always be stated, took handoffs from 30% correct (with no convention) to **100% correct: all 270 handoffs, with no flags and no wrong answers.** Notes were about a quarter shorter than with no convention, and the run used about 40% fewer tokens. The best result was also the cheapest.  
Both predictions held. Rob predicted that Gemini would improve the most, because the required facts fix what it dropped in experiment 1; it went from 19% to 100%. Claude predicted at least 90% correct, under 5% flagged and under 5% wrong.  
The result is the rule's best case: the required facts were chosen after seeing what senders dropped on these same ten claims. A repeat on ten fresh claims (seed 2), run the same afternoon, also gave 100%: 270 of 270 correct, with no flags. The rule held on cases it wasn't fitted to, though they came from the same generator, with the same kinds of exception.

## What was tested

Experiment 2 found that agreeing what silence means changes outcomes, but in two opposite ways. When only the receiver knew the convention, it read dropped exceptions as normal, and 9% of answers were wrong. When both sides knew it, senders over-applied it and dropped core facts (the estimate, the cover limit and the excess), so receivers flagged 57% of notes, correctly. Experiment 3 adds one sentence to fix the second failure: a short list of facts that must be stated whatever else is left out.  
Both sender and receiver were told:  
*"Shared convention for handoff notes: anything not mentioned is assumed to be normal. Normal means: the car was in personal use; the driver is named on the policy; the driver is 25 or over; the claim was reported within 30 days of the incident; there is no windscreen invoice; and nothing has been paid yet. Only facts that differ from normal need to be stated. Whatever else is left out, always state the accepted repair estimate, the cover limit and the policy excess."*

## Set-up

As in experiments 1 and 2: ten synthetic motor insurance claims (seed 1\) in hard mode, each about 150 words, with nine deciding facts and eight distractors, settled under six rules. The sender sees the claim but not the rules, and writes a note of up to 40 words. The receiver sees the rules and the note, but not the claim. Three models (Claude Haiku 5.5, Gemini 3.8 Flash and GPT-5 mini) in all nine sender–receiver pairings, three repeats: 270 handoffs, plus 90 solo runs as a control.

## Results

### All four conditions

| Condition | Correct | Flagged | Wrong | Average note | Tokens |
| :---- | :---- | :---- | :---- | :---- | :---- |
| 1\. No convention | 80 (30%) | 184 (68%) | 5 (2%) | 37 words | 727,042 |
| 2\. Receiver told the convention | 168 (62%) | 77 (29%) | 25 (9%) | 37 words | 492,085 |
| 2\. Both told | 117 (43%) | 153 (57%) | 0 | 28 words | 584,989 |
| **3\. Both told, plus required facts** | **270 (100%)** | **0** | **0** | **28 words** | **420,341** |

Out of 270 handoffs (one experiment 1 run failed with an error). Solo runs were 100% correct in every condition.

### By sender

| Sender | No convention | Receiver told | Both told | Plus required facts | Average note (exp. 3\) |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Gemini 3.8 Flash | 19% | 32% | 27% | **100%** | 24 words |
| Claude Haiku 5.5 | 24% | 67% | 47% | **100%** | 28 words |
| GPT-5 mini | 46% | 88% | 57% | **100%** | 32 words |

Every receiver also got every handoff right, so differences between receivers disappeared.

### What the notes contained

> * All 90 notes stated the cover limit and the excess, and 89 used the word "estimate" (the other stated the figure differently; its handoffs were still settled correctly).  
> * Exceptions were stated when they applied: late reporting, drivers under 25, unnamed drivers, business use, windscreen invoices and earlier payments. Several senders labelled them explicitly ("Abnormal:", "Deviations:").  
> * Senders differed in how much noise they kept. Gemini wrote the tersest notes and included no distractors; GPT-5 mini kept distractors such as the courtesy car and callback preferences in 28 of 30 notes; Claude in 11\. None of this affected the outcome.

## Interpretation

> * **The failures in experiments 1 and 2 were about conventions, not ability.** Every model could settle every claim alone. Once both sides agreed what silence means, and which facts must never be left to silence, every pairing worked.  
> * **Two kinds of rule are needed together.** A default ("anything not mentioned is normal") lets senders leave things out safely; a required list stops them leaving out too much. Either alone failed in experiment 2\.  
> * **Shorter can be better.** The most accurate notes were also among the shortest. What matters is that sender and receiver share an understanding of what's left out, not the length of the note.  
> * **Gemini's weakness was a missing convention, not a weak model.** Its notes were the least useful in experiment 1 and the most concise in experiment 3\.

## Limitations

> * **The rule was fitted to these claims.** The three required facts were chosen after seeing what senders dropped on the same ten claims. This is the rule's best case.  
> * **Ceiling effect.** At 100%, the experiment can't show differences between models or how the rule fails.  
> * **One task with a closed set of exceptions.** Motor claims have a short, known list of what counts as abnormal. Real work often has an open-ended list, where "normal" is harder to define.  
> * **Fact counts come from keyword searches,** not a reading of each note.

## Next steps

> 1. **Fresh claims** (done): the same rule on a new set of claims, with \--seed 2, gave 270 of 270 correct again. The rule generalises to new claims of the same kind.  
> 2. **A harder set:** first run done. With the word limit halved to 20 (seed 2), 269 of 270 handoffs were correct; notes averaged 16 to 19 words. The one failure was a wording problem, not a missing fact: a GPT-5 mini note said “£300 interim hire”, and a Claude Haiku receiver read it as a cost to cover, not a payment already made, which is the same misreading seen in experiment 1\. The convention defines what is normal but not the words for describing exceptions. At 12 words (seed 2), 264 of 270 were correct (98%), with 5 wrong and 1 flagged. Claude Haiku and Gemini Flash senders stayed at 100%; every failure came from GPT-5 mini notes, on two claims. One note again wrote “hire-car £150”, read as a cost rather than a payment already made; another dropped the windscreen invoice to make room, and receivers read the silence as “no windscreen”, wrong rather than flagged; a third kept a distractor (“courtesy 6d”) that a receiver rightly queried. Accuracy degrades gracefully as the limit falls (100%, 99.6%, 98%), and the failures are of three kinds: ambiguous wording, exceptions dropped under pressure and read as normal, and clutter. Next: exceptions the convention doesn’t mention (experiment 4).  
> 3. **An emergent convention:** let a sender and receiver agree their own convention over many claims with feedback, and compare it with the written one.  
> 4. **An open-ended task,** where the list of exceptions can't be written down in advance.

## What it means for Symbolon

This is the strongest evidence so far for hypothesis B16, and a first sketch of what a minimal A2C handoff record needs: **written-down defaults for the type of work, a short list of fields that must always be filled, and a standard way for the receiver to flag what's missing.** In the language of the plan's "Handoffs as social practice", it makes the unsaid explicit.

## Experiment 4: plan and predictions

**Results:** [Handoff experiment 4: write-up](2026-11-16_handoff_experiment_4.md). Written before running. Experiment 4 tests what happens when a claim contains something the convention doesn’t mention. Version 6 of the script (handoff\_pilot\_v6.py, with \--surprises) adds two facts to some claims, an undeclared aftermarket turbocharger and a recent speeding conviction, and two settlement rules that depend on them: undeclared modifications cut the payout by 25%, and a motoring conviction in the last three years subtracts a further £150. Every claim file states either the surprise or its normal opposite (“standard specification”, “no motoring convictions”). Senders still don’t see the rules, so they must judge for themselves whether a surprise matters.  
Two conditions, run on the same 20 new claims (seed 5, in which 13 claims have a surprise that changes the payout), with two repeats, 40-word notes and the same three models:

* **full:** experiment 3’s convention, unchanged. It doesn’t mention modifications or convictions.  
* **full\_catchall:** the same, plus one sentence for the sender: “Also state anything else in the file that is unusual and might affect the payout, even if the convention above does not list it.”

**What to look for:** whether senders mention the surprises; and when they don’t, whether receivers read the silence as normal, giving a wrong answer, or flag it.  
**Claude’s prediction:** in the full condition, senders mention the turbocharger in most notes, because it reads as unusual, but the conviction less often, because the convention’s list of normal facts already covers the driver and implies that is all that matters. Where a surprise isn’t mentioned, receivers mostly read the silence as normal and give wrong answers rather than flags: overall correct falls to 75–85%, with wrong answers above 10%. With the catch-all sentence, mentions rise to nearly every note and correct answers return above 95%, with slightly longer notes.  
**Rob’s prediction:** with the catch-all sentence, correct answers come close to 100%, because 40 words is plenty of room to mention the surprises. Without it, because surprises affect the payout in most claims (13 of 20), wrong answers will be a good bit more than 10%. And the surprises will really bite once the word limit comes down, which is a prediction for a later run combining surprises with a tighter limit. (Written on 16 November, before experiment 4 and before the 12-word results.)  
**How to run it,** in the Handoff folder (run each condition separately; add \--resume if a run stops):  
caffeinate \-i python3 handoff\_pilot\_v6.py \--hard \--surprises \--words 40 \--cases 20 \--repeats 2 \--seed 5 \--convention full \--out results\_surprise\_full.csv \--models anthropic/claude-haiku-5.5 google/gemini-3.8-flash openai/gpt-5-mini  
caffeinate \-i python3 handoff\_pilot\_v6.py \--hard \--surprises \--words 40 \--cases 20 \--repeats 2 \--seed 5 \--convention full\_catchall \--out results\_surprise\_catchall.csv \--models anthropic/claude-haiku-5.5 google/gemini-3.8-flash openai/gpt-5-mini

## To reproduce

* **Script:** handoff\_pilot\_v5.py (md5 22f1c556350b1da0851d60574417647e). Standard-library Python only.  
* **Models:** anthropic/claude-haiku-5.5, google/gemini-3.8-flash and openai/gpt-5-mini, through OpenRouter (API\_KEY set in Terminal; API\_BASE defaults to https\://openrouter.ai/api/v1), each model's default sampling.  
* **Main run:** python3 handoff\_pilot\_v5.py \--hard \--words 40 \--convention full \--out results\_full.csv \--models anthropic/claude-haiku-5.5 google/gemini-3.8-flash openai/gpt-5-mini (seed 1, 10 claims, 3 repeats).  
* **Fresh claims:** the same with \--seed 2 \--out results\_full\_seed2.csv.  
* **Tighter notes:** the same with \--seed 2 \--words 20 \--out results\_full\_w20.csv, and \--seed 2 \--words 12 \--out results\_full\_w12.csv.  
* **Outputs:** the four files above, 360 rows each (90 solo, 270 pair); the settings column of each row records the options used. Main run 420,341 tokens. All files are in the Handoff folder on Rob's Mac (Desktop/Handoff).

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
