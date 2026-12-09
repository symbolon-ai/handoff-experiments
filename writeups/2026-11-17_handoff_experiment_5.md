# Project Symbolon: handoff experiment 5

*Run 16–17 November 2026 on Rob's Mac, through OpenRouter (finished 00:27 on 17 November). Script: handoff\_pilot\_v6.py. Written up 20 November 2026 from the results file; the headline figures first appeared in the next steps of the handoff experiment 4 write-up. Prediction: Rob's, recorded in the experiment 3 write-up before experiment 4 ran.*

## Summary

Experiment 5 repeated experiment 4's better condition (the convention plus a catch-all sentence for the sender) with the note limit halved from 40 to 20 words. Correct settlements fell from 91% to 84%, wrong ones rose from 7% to 11%, and flags from 2% to 6%. Rob's prediction that surprises would "really bite once the word limit comes down" held, though less sharply than halving the limit might suggest.

> * **Under pressure, senders cut the surprise they judged less relevant.** Every sender kept the undeclared turbocharger in every note where it mattered. The speeding conviction was dropped more often: Claude Haiku kept it in all 16 notes, GPT-5 mini in 13 and Gemini Flash in 6\.  
> * **Gemini's notes caused most of the harm.** 30 of the 39 wrong settlements came from Gemini's notes, and the other 9 from GPT-5 mini's. Claude Haiku's notes led to no wrong settlements.  
> * **Compression stripped qualifiers.** Some notes kept the conviction but dropped its year, so the receiver couldn't tell whether it fell within the three-year window: the loss of conditions that Facts Without Rules (2026) describes.  
> * **Questions came where something was mentioned, not where something was missing.** Claude Haiku, as receiver, made 18 of the 20 flags, mostly asking for the conviction's date or whether there was one. The other receivers assumed. All three got 13 settlements wrong.

Experiment 5's notes became the baseline for the readback, flags, eggs, context-ladder and mixed-teams experiments.

## Design

As in experiment 4: 20 synthetic motor claims (seed 5), hard mode, two repeats, three models (Claude Haiku 5.5, Gemini 3.8 Flash and GPT-5 mini) in all nine sender–receiver pairings, giving 360 handoffs and 120 solo runs. Two surprises with their own rules: an undeclared aftermarket turbocharger (payout cut by 25%) and a motoring conviction in the last three years (a further £150 off). Thirteen claims have a surprise that changes the payout. The convention was experiment 4's full\_catchall: agreed defaults, three required facts, and "also state anything else in the file that is unusual and might affect the payout". The only change from experiment 4 was the note limit: 20 words instead of 40\.

## Results

| Condition | Correct | Flagged | Wrong |
| :---- | :---- | :---- | :---- |
| Experiment 4, catch-all, 40 words | 329 of 360 (91%) | 7 (2%) | 24 (7%) |
| Experiment 5, catch-all, 20 words | 301 of 360 (84%) | 20 (6%) | 39 (11%) |

Solo runs were 120 of 120 correct.

### By sender and by receiver

| Model | As sender: correct / flagged / wrong (of 120\) | As receiver: correct / flagged / wrong (of 120\) | Average note |
| :---- | :---- | :---- | :---- |
| Claude Haiku 5.5 | 115 / 5 / 0 | 89 / 18 / 13 | 19 words |
| Gemini 3.8 Flash | 85 / 5 / 30 | 106 / 1 / 13 | 16 words |
| GPT-5 mini | 101 / 10 / 9 | 106 / 1 / 13 | 19 words |

### What the notes kept

Counted by keyword search of the 120 notes (40 per sender), on claims where the surprise changed the payout:

| Sender | Turbocharger mentioned | Conviction mentioned |
| :---- | :---- | :---- |
| Claude Haiku 5.5 | 14 of 14 | 16 of 16 |
| Gemini 3.8 Flash | 14 of 14 | 6 of 16 |
| GPT-5 mini | 14 of 14 | 13 of 16 |

Each note was read by all three receivers, so in handoffs these are 48, 18 and 39 of 48 for the conviction, as reported in the experiment 4 write-up. All 39 wrong settlements were on claims with a conviction (21 with a conviction alone, 18 with both surprises). Of the 35 notes that mentioned the conviction, 7 gave no year. The experiment 4 write-up's figure, 27 of 105 handoffs, came from a looser keyword count; the recount here is 21 of 105\.

## Prediction

**Rob, before experiment 4:** "the surprises will really bite once the word limit comes down." **Held, moderately.** Wrong settlements rose by half (24 to 39), concentrated on the surprise that senders thought least relevant.

## Interpretation

> * **Less room means more judgement about relevance, made by the sender, without the rules.** Each note was written independently, with no memory of other claims, so what a sender cut reflects what the model brings from training and cues in the file (the turbocharger was described as "not declared to the insurer"), not anything learned during the run.  
> * **Dispositions held.** Claude stayed inclusive and its receivers stayed cautious; Gemini stayed literal; GPT-5 mini fell between. These are the same dispositions seen in experiments 1 to 4\.  
> * **A gap readback could close.** Most wrong settlements came from a missing fact that the receiver had no cue to ask about. This set up the readback experiment, which reused these notes exactly.

## Caveats

> * One seed, 20 claims, three models; each note was read by three receivers, so handoffs are not independent.  
> * Mentions are counted by keyword search.  
> * The 40-word comparison is with experiment 4, run a few hours earlier on the same claims.

## To reproduce

> * **Script:** handoff\_pilot\_v6.py (md5 09b67754cc54ee0f5b57ca11e3b4f273). Standard-library Python only.  
> * **Models:** anthropic/claude-haiku-5.5, google/gemini-3.8-flash and openai/gpt-5-mini, through OpenRouter (API\_KEY set in Terminal), each model's default sampling.  
> * **Command:** caffeinate \-i python3 handoff\_pilot\_v6.py \--hard \--surprises \--words 20 \--cases 20 \--repeats 2 \--seed 5 \--convention full\_catchall \--out results\_surprise\_catchall\_w20.csv \--models anthropic/claude-haiku-5.5 google/gemini-3.8-flash openai/gpt-5-mini. Add \--resume if it stops.  
> * **Output:** results\_surprise\_catchall\_w20.csv (480 rows: 120 solo, 360 pair). The settings column of each row records the options used. In the Handoff folder on Rob's Mac.

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
