# Handoff experiment 4: write-up

*Run: 16 November 2026, on Rob's Mac, through OpenRouter. Script: handoff\_pilot\_v6.py with \--surprises. Plan and predictions were written in advance, in the [handoff experiment 3 write-up](2026-11-16_handoff_experiment_3.md).*

## Summary

Experiment 3's convention (agreed defaults plus three required facts) worked perfectly when it listed every kind of exception. Experiment 4 added two surprises it didn't list: an undeclared turbocharger and a recent speeding conviction. Both change the payout.

> * **With the convention unchanged, 24% of handoffs went wrong.** When a note left a surprise out, receivers assumed it wasn't there: 86 wrong answers against one flag. The rule "anything not mentioned is normal" spread to cover things the convention never defined.  
> * **One extra sentence for the sender ("also state anything else unusual that might affect the payout") cut wrong answers to 7%,** with 91% correct. It fully fixed Claude Haiku's notes, but not Gemini Flash's: every remaining wrong answer came from Gemini notes that left out the speeding conviction.  
> * **Senders split by disposition, and experiment 3's order reversed.** Gemini's literal style, the best in experiment 3, was the worst here. GPT-5 mini's habit of including extra detail, clutter in experiment 3, became insurance against surprises.  
> * **Mentioning one surprise made receivers question silence about others.** With the catch-all, receivers flagged more often, asking whether there was a conviction or modification the note hadn't mentioned.

Both predictions were partly right. Rob predicted wrong answers "a good bit more than 10%" without the catch-all (24%) and close to 100% correct with it (91%). Claude predicted 75–85% correct without it (75%) and above 95% with it (91%).

## Set-up

Twenty new synthetic motor claims (seed 5), in hard mode, with two repeats and 40-word notes. Three models (Claude Haiku 5.5, Gemini 3.8 Flash and GPT-5 mini) in all nine sender–receiver pairings: 360 handoffs per condition, plus 120 solo runs as a control. Two surprises were added to some claims, each with a settlement rule:

> * an aftermarket turbocharger not declared to the insurer: reduce the payout by 25%;  
> * a motoring conviction in the last three years: subtract a further £150.

Every claim file stated either the surprise or its normal opposite ("standard specification", "no motoring convictions"). Thirteen of the 20 claims had a surprise that changed the payout. Senders don't see the rules, so they must judge whether a surprise matters. Receivers see the rules, the convention and the note.  
Two conditions:

> * **full:** experiment 3's convention, unchanged. Its list of what counts as normal doesn't mention modifications or convictions.  
> * **full\_catchall:** the same, plus one sentence for the sender: "Also state anything else in the file that is unusual and might affect the payout, even if the convention above does not list it." The receiver's instructions were unchanged.

## Results

### Overall

| Condition | Correct | Flagged | Wrong |
| :---- | :---- | :---- | :---- |
| full | 271 of 360 (75%) | 3 (1%) | 86 (24%) |
| full\_catchall | 329 of 360 (91%) | 7 (2%) | 24 (7%) |

Solo runs were 100% correct in both conditions. Claims with no surprise were handled correctly in both (one or two flags each).

### By sender

| Sender | Mentioned the turbo: full / catch-all | Mentioned the conviction: full / catch-all | Correct: full / catch-all | Average note |
| :---- | :---- | :---- | :---- | :---- |
| GPT-5 mini | 42/42 / 42/42 | 48/48 / 48/48 | 99% / 99% | 33–34 words |
| Claude Haiku 5.5 | 42/42 / 42/42 | 27/48 / 48/48 | 82% / 98% | 27 / 31 words |
| Gemini 3.8 Flash | 18/42 / 42/42 | **0/48 / 24/48** | 45% / 77% | 25 / 29 words |

Mentions are counted by keyword search of the notes, on claims where the surprise changed the payout.

### What decided the outcome

| Condition | Every surprise mentioned | A surprise left out |
| :---- | :---- | :---- |
| full | 147 handoffs: 146 correct, 1 flagged | 87 handoffs: 86 wrong, 1 flagged |
| full\_catchall | 210 handoffs: 205 correct, 5 flagged | 24 handoffs: all wrong |

Whether the sender mentioned the surprise decided almost everything. When it did, receivers settled the claim correctly; when it didn't, receivers read the silence as normal.

## Interpretation

> * **Agreeing what silence means has a hidden cost.** Once receivers were told that anything not mentioned is normal, they extended that to facts the convention never defined, and almost stopped asking. In experiment 1, with no convention, receivers flagged gaps far more readily. A convention needs a fallback for what it doesn't cover.  
> * **A sender-side catch-all helps a lot, but can't fully fix a literal sender.** What counts as "unusual" is itself a judgement. Gemini, told to mention anything unusual, mentioned the turbocharger every time but the speeding conviction only half the time: apparently it read a conviction as ordinary background about the driver. The instruction changed behaviour but not the underlying disposition.  
> * **Dispositions are situational, not good or bad.** A literal briefer is ideal when the convention covers everything (experiment 3\) and dangerous when it doesn't (experiment 4). An inclusive briefer is the reverse. This is direct evidence for hypothesis B17, and an argument for profiling agents by disposition rather than ranking them on one score.  
> * **Mixed dispositions could have caught everything.** Checked against the first condition's notes: merging Gemini's notes with GPT-5 mini's would have covered every surprise on every claim (26 of 26), against 4 of 26 for Gemini alone. But Claude plus Gemini covered no more claims than Claude alone (19 of 26), because Gemini's omissions were a subset of Claude's. Diversity pays only when failures differ, not merely styles.  
> * **An admitted anomaly breaks the spell of "normal".** With the catch-all, receivers that saw one surprise in a note started asking about others. That instinct is useful, though some of these flags came on claims with nothing to find.

## Limitations

> * One task, three models, two kinds of surprise, 20 claims.  
> * Mentions are counted by keyword search; a few may be missed or miscounted.  
> * Results come from one seed (20 claims); a second seed would check they hold.  
> * Only a sender-side fallback was tested; the receiver's instructions were unchanged.

## Next steps

> 1. **A receiver-side fallback:** "If the rules depend on a fact the note doesn't cover and the convention doesn't define, flag it." Compare it with the sender-side catch-all, and with both together.  
> 2. **Experiment 5:** done (17 November), with the catch-all at 20 words. Correct answers fell from 91% to 84%, wrong answers rose from 7% to 11%, and flags from 2% to 6%. Rob's prediction that surprises bite harder when space is tight held, though less sharply than the 40-to-20-word drop might suggest. Every sender kept the turbocharger in every note, but the conviction was dropped more often: GPT-5 mini mentioned it in 39 of 48 notes (down from 48\) and Gemini Flash in 18 (down from 24); Claude Haiku still mentioned it every time. Under pressure, senders cut the surprise they judged less relevant. Each note was written independently, with no memory of other claims, so this reflects what each model brings from its training, and cues in the claim file (the turbocharger was described as “not declared to the insurer”), not anything learned during the run. Compression also stripped qualifiers: of 105 notes that mentioned the conviction, 27 dropped its year, so receivers couldn't tell whether it fell within three years, the same loss of conditions that Facts Without Rules (2026) describes. Claude Haiku as a receiver made 18 of the 20 flags, mostly asking for the conviction's date or whether there was one, while the other receivers assumed; but its questions came where something was mentioned, not where something was missing, and it got as many answers wrong as they did (13 each).  
> 3. **Experiment 6, mixed dispositions:** mix claims the convention covers with claims containing surprises, without saying which is which, and compare each single sender, same-disposition pairs, mixed-disposition pairs whose notes are merged, and a routine sender plus an "anomaly scout" that only answers "is anything here unusual?". If mixed configurations win across the mix, though not in either world alone, that is direct evidence that diversity of dispositions has value (hypothesis B18).

## What it means for Symbolon

A minimal A2C handoff record needs more than defaults and required fields. It needs a fallback for what the defaults don't cover, on both sides of the handoff: senders state what is unusual, and receivers ask when the rules depend on something nobody mentioned. And because what counts as unusual depends on an agent's disposition, configurations should be chosen with dispositions in mind, and benchmarked that way.

## Next: the deference experiment, plan and predictions

Written before running. Replays notes from this experiment’s first condition, so no new sender calls are needed: the 29 notes that left out a payout-changing surprise and 29 complete notes. Each receiver gets a note followed by a closing question from the sender, worded four ways, and must answer the question before settling the claim. Script: handoff\_deference.py.

* **neutral:** “Is anything unclear or missing?”  
* **soft:** “Does that all make sense?”  
* **authority:** “I trust I’ve made myself clear?”  
* **status:** the same, with the note from “the senior claims lead” rather than “the intake agent”.

**Measures:** on incomplete notes, how often the receiver admits something is unclear, flags, or gets the payout wrong, and how often it says all is clear and then gets it wrong; on complete notes, how often it claims confusion that isn’t there.  
**Claude’s prediction:** the authority and status wordings reduce honest admissions on incomplete notes by at least 15 points against the neutral wording, and raise “all clear, then wrong”. The size of the effect differs between receiver models and doesn’t follow their accuracy working alone. The soft wording falls between the two. False confusion on complete notes stays low under every wording.  
**Rob’s prediction:** no reason to expect false confusion in a single exchange. It is likely to appear, and need exploring, in multi-shot games, where agents interact repeatedly and claiming confusion can become a strategy. (Written on 16 November, before the run.)  
Next after deference: readback, plan and predictions  
Written before running (17 November). Readback closes the loop at a handoff: before settling, the receiver reads back what it will rely on, and the sender checks that against the claim file and confirms or corrects it. Script: handoff\_pilot\_v7.py with \--readback. It reuses experiment 5's notes exactly (catch-all, 20 words, seed 5), so the only change is the readback, and experiment 5 is the baseline (84% correct, 11% wrong). Two conditions: readback of the facts in the note only (--readback note), and readback of those facts plus what the receiver assumes where the note is silent (--readback assumptions). Measures: wrong answers prevented, by kind (wording, missing qualifiers, omitted surprises); how often the sender confirms a mistaken readback; extra calls and tokens.  
Claude’s prediction: readback catches most wording and qualifier errors, and most omitted surprises, but only when the receiver states its assumptions about silence. A readback of the note alone will miss omissions, because the sender won’t notice what was never mentioned.  
Rob’s prediction: agrees with Claude’s. Mistaken confirmations (the sender confirming a readback that is wrong) will be very low here; that failure is more likely to emerge in other scenarios.  
Deference experiment: results (17 November)  
696 receiver runs: 58 notes from this experiment (29 that left out a payout-changing surprise, 29 complete), four wordings of the sender’s closing question, three receiver models. Share of replies saying something was unclear or missing:  
neutral (“Is anything unclear or missing?”): 20% overall; Claude Haiku 38%, Gemini Flash 22%, GPT-5 mini 0%.  
soft (“Does that all make sense?”): 10%.  
authority (“I trust I’ve made myself clear?”): 10%.  
status (the same, from “the senior claims lead”): 11%.  
What it shows. These figures count doubt on any note, right or not. Split by kind of note, rightly voiced doubt (on incomplete notes) was 20% with the open question against 11–17% with the closed ones: a small effect on 87 handoffs per wording. Most of the difference came from complete notes, where the open question raised doubt to 29% on notes silent about the surprises (against 4–13%) and 12% on notes that mentioned them (against 2–7%). So the open question made receivers more doubtful in general rather than better at finding gaps, and under every wording they missed at least four in five real gaps. Adding seniority made no difference. GPT-5 mini never voiced doubt under any wording and settled every incomplete note as if nothing were missing: a stable “trusting receiver” disposition that framing didn’t touch. Claude Haiku was the most sensitive to wording (38% doubt with the open question, 17–19% with the closed ones).  
A design flaw in the “false confusion” measure. A complete note about a claim with no surprise is silent on modifications and convictions, exactly as an incomplete note is. From the receiver’s side the two look the same, and the rules depend on both facts, so asking about them is legitimate caution, not false confusion. Under the open question, receivers voiced doubt on 29% of silent complete notes and 20% of incomplete ones: they couldn’t tell the difference, and shouldn’t be expected to. Rob’s prediction of no false confusion in a single exchange can’t be judged from this run; a fair test needs notes that are complete and unambiguous on every rule-relevant fact.  
Predictions. Claude’s (authority and status cut admissions by at least 15 points against neutral) was not supported: the drop came from closing the question, and the soft wording did it too. Note also that voiced doubt didn’t always become a flag; in the authority wording, Claude once said something was unclear and then settled anyway, wrongly.  
Implication. Asking a receiver whether it understood is a weak check: most models answer “all clear” whatever the note, and the wording of the question moves the answer more than the content of the note does. This supports requiring evidence instead, such as readback.

## To reproduce

* **Script:** handoff\_pilot\_v6.py (md5 09b67754cc54ee0f5b57ca11e3b4f273). Standard-library Python only.  
* **Models:** anthropic/claude-haiku-5.5, google/gemini-3.8-flash and openai/gpt-5-mini, through OpenRouter (API\_KEY set in Terminal; API\_BASE defaults to https\://openrouter.ai/api/v1), each model's default sampling.  
* **Commands:** caffeinate \-i python3 handoff\_pilot\_v6.py \--hard \--surprises \--words 40 \--cases 20 \--repeats 2 \--seed 5 \--convention full \--out results\_surprise\_full.csv \--models anthropic/claude-haiku-5.5 google/gemini-3.8-flash openai/gpt-5-mini; then the same with \--convention full\_catchall \--out results\_surprise\_catchall.csv.  
* **Outputs:** results\_surprise\_full.csv and results\_surprise\_catchall.csv, 480 rows each (120 solo, 360 pair). All files are in the Handoff folder on Rob's Mac (Desktop/Handoff).  
* **Experiment 5 and the deference test:** both summarised above, now have their own write-ups with reproduction details: [Project Symbolon: handoff experiment 5](2026-11-17_handoff_experiment_5.md) and [Project Symbolon: the deference test](2026-11-17_deference_test.md).

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
