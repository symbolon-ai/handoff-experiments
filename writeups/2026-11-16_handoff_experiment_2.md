# Handoff experiment 2: write-up

16 November 2026 · Rob · Follows [Handoff experiment 1: write-up](2026-11-16_handoff_experiment_1.md). Plan and predictions written in advance: Handoff experiment 2: plan and predictions

## Summary

Experiment 1 found that receivers often refused to settle claims because senders left the normal case unsaid. Experiment 2 told one or both sides a shared convention: anything not mentioned is normal, and what normal means. The convention removed those flags, but the flags did not disappear, because a new gap opened.

> * **Telling only the receiver doubled correct payouts, from 30% to 62%, but made wrong answers five times as common** (from 5 to 25 of 270). Receivers now read a dropped exception, such as a driver under 25, as normal.  
> * **Telling both sides made senders over-apply the convention.** Every sender now reported every exceptional fact. But told that "only facts that differ from normal need to be stated", they also left out the basic figures, such as the cover limit, which have no "normal". Correct payouts reached only 43% and 57% of handovers were flagged.  
> * **Every flag in that condition was justified, and there were no wrong answers.** All three receivers reached the same outcome on every note: either the note was clearly enough, or clearly not.

Neither Rob's prediction (flags disappear) nor Claude's (at least 90% correct for every sender) held. Senders had room to spare, using about 30 of their 40 words; knowing what could be left out, they left out too much. The convention said what may go unsaid but not what must always be said. Experiment 3 adds that.

## Predictions and results

| Whose | Condition | Prediction, as written in advance | Result |
| :---- | :---- | :---- | :---- |
| Rob | Both | Flags disappear | **Not supported.** 57% of pair runs were flagged. All but 6 of the 153 flags asked for the cover limit, which senders had left out |
| Claude | Receiver only | Flags fall below 5% of pair runs | **Not supported** overall (29%). But flags on notes that held everything needed fell from 99 to 6, so the targeted flags did almost disappear |
| Claude | Receiver only | Wrong answers rise | **Supported.** From 5 to 25 |
| Claude | Receiver only | Correct for each sender's notes about 83% (Haiku), 43% (Gemini), 93% (GPT-5 mini) | **Direction right, levels too high:** 67%, 32% and 88%. The prediction ignored notes missing the cover limit |
| Claude | Both | Flags below 5% and at least 90% correct for every sender | **Not supported.** 43% correct overall |
| Claude | Both | Gemini Flash improves most | **Partly supported.** Its notes went from 16 to 30 of 30 containing every exceptional fact, but its correct payouts rose only from 17 to 24 of 90 |
| Both | All | Solo stays at 100%, with no flags | **Supported** in every condition |

## Design

Everything was the same as experiment 1: the same three models (anthropic/claude-haiku-5.5, google/gemini-3.8-flash, openai/gpt-5-mini), the same ten hard claims (seed 1), three repeats, a 40-word note limit, and receivers told not to guess. The only change was a shared convention:  
*"Shared convention for handoff notes: anything not mentioned is assumed to be normal. Normal means: the car was in personal use; the driver is named on the policy; the driver is 25 or over; the claim was reported within 30 days of the incident; there is no windscreen invoice; and nothing has been paid yet. Only facts that differ from normal need to be stated."*  
Receivers given the convention were also told: "Apply this convention when reading a handoff note."

| Condition | Sender told | Receiver told | Run | Tokens |
| :---- | :---- | :---- | :---- | :---- |
| None (experiment 1\) | No | No | 16 Nov, completed 08:53 | 727,042 |
| Receiver only | No | Yes | 16 Nov, completed 10:12 | 492,085 |
| Both | Yes | Yes | 16 Nov, completed 11:37 | 584,989 |

Script: handoff\_pilot\_v4.py, with \--convention receiver and \--convention both. Each condition was 360 runs: 90 solo and 270 pair.

## Results

### Outcomes

| Condition | Correct | Flagged | Wrong |
| :---- | :---- | :---- | :---- |
| None | 80 (30%) | 184 (68%) | 5 (2%) |
| Receiver only | 168 (62%) | 77 (29%) | 25 (9%) |
| Both | 117 (43%) | 153 (57%) | 0 |

Out of 270 pair runs per condition. One baseline run failed with an error. Solo was 30 of 30 correct for every model in every condition, with no flags.

### By sender

Correct / flagged / wrong, out of 90 runs per sender.

| Sender | None | Receiver only | Both |
| :---- | :---- | :---- | :---- |
| Claude Haiku | 22 / 68 / 0 | 60 / 22 / 8 | 42 / 48 / 0 |
| Gemini Flash | 17 / 72 / 0 (1 error) | 29 / 51 / 10 | 24 / 66 / 0 |
| GPT-5 mini | 41 / 44 / 5 | 79 / 4 / 7 | 51 / 39 / 0 |

Receivers' results were close to identical in the "both" condition: each receiver had 39 correct, 51 flagged and 0 wrong, and all three reached the same outcome on every note. In the receiver-only condition, Gemini Flash remained the least cautious receiver, with the most correct (59) and the most wrong (10).

### What the notes contained

Counts come from a keyword search of the notes and may be slightly off. "Every fact needed" means every exceptional fact that changed the payout plus the estimate, cover limit and excess. For a declined claim, one reason to decline is enough.

| Measure | None | Receiver only | Both |
| :---- | :---- | :---- | :---- |
| Notes with every exceptional fact (Haiku / Gemini / GPT, of 30\) | 25 / 16 / 28 | 27 / 17 / 29 | 30 / 30 / 30 |
| Cover limit stated, where needed (of 24\) | 21 / 9 / 24 | 18 / 8 / 23 | 8 / 2 / 13 |
| Notes with every fact needed (of 30\) | 23 / 11 / 28 | 22 / 10 / 28 | 14 / 8 / 17 |
| Normal facts stated | Some, mostly by GPT-5 mini | Some, mostly by GPT-5 mini | None, by any sender |
| Average note length, words | 37 / 35 / 38 | 37 / 35 / 38 | 30 / 25 / 31 |

Sender behaviour barely changed in the receiver-only condition, as expected, since senders were told nothing new. In the "both" condition it changed sharply. Senders stopped stating normal facts and included every exception, but they also cut the figures the convention didn't mention. Gemini Flash stated the repair estimate in only 6 of 24 notes that needed it, and the cover limit in 2\.

### How outcomes depended on the note

| Condition | Notes with every fact needed | Notes missing something |
| :---- | :---- | :---- |
| None | 186 runs: 79 correct, 104 flagged, 2 wrong, 1 error | 84 runs: 1 correct, 80 flagged, 3 wrong |
| Receiver only | 180 runs: 165 correct, 9 flagged, 6 wrong | 90 runs: 3 correct, 68 flagged, 19 wrong |
| Both | 117 runs: all correct | 153 runs: all flagged |

The convention changed how complete notes were read: from 79 of 186 settled correctly with no convention, to 165 of 180 when the receiver was told it, and all 117 when both were told. Flags on complete notes that asked only about normal facts fell from 99 to 6 to 0\.  
It also changed how incomplete notes were read. With the convention, a receiver could no longer tell a dropped exception from a normal case. In the receiver-only condition, 19 incomplete notes led to wrong payouts: 13 had dropped an under-25 driver, and 6 a late report. In the "both" condition, senders stopped dropping exceptions, so this failure disappeared.

### Wrong answers on complete notes

Six wrong payouts in the receiver-only condition came from notes that held every fact. Both causes repeat earlier findings:

> * Two came from a Claude Haiku note saying a claim was "reported 30 days late". The rule cuts the payout only after more than 30 days, so the word "late" misled the receiver. The same note wording caused the same error in the 15 November pilot.  
> * Four came from GPT-5 mini notes saying "Interim hire £150". Receivers read it as a cost, not a payment already made, as Gemini Flash did twice in experiment 1\.

## Interpretation

> * **The convention worked on the problem it targeted.** Flags on complete notes that asked only for normal facts fell from 99 to 6 when the receiver knew the convention, and to none when both did. This confirms that most of experiment 1's convention flags came from how silence was read.  
> * **A rule about the unsaid gets over-applied.** Told what may be left out, senders left out more: figures that have no normal value. Human handover templates handle this by pairing stated defaults with required fields. The convention gave only the defaults.  
> * **Who knows the convention changes where the risk sits.** When only the receiver knows it, the receiver fills every gap with "normal", so more work is completed and more of it is wrong. When both know it, senders state every exception and receivers can trust silence, so the remaining gaps are visible and get flagged.  
> * **Shared conventions made receivers interchangeable.** In the "both" condition all three receivers reached identical outcomes on every note. Differences between receivers in experiment 1 came from different ways of reading ambiguous notes; once notes were unambiguous, those differences vanished.  
> * **Some phrasing problems persist across conditions.** "30 days late" and "Interim hire £150" caused wrong answers both with no convention and with the receiver-only convention, though not every time they appeared. "Interim hire" appeared in 33 runs in the "both" condition without causing an error. These are failures of wording, not of convention, and a shared form with fixed fields would remove them.

## Limitations

> * Ten claims, three repeats, three models; each note was read by three receivers, so pair results are not independent.  
> * The baseline was run earlier the same day, before the other two conditions.  
> * Results apply to this wording of the convention. Its final sentence is the likely cause of the over-application.  
> * Fact counts come from a keyword search of the notes.  
> * The convention tells senders which facts the rules depend on, so the "both" condition mixes knowing what may be left out with knowing what matters.

## Experiment 3: plan and predictions

Written before running. Experiment 3 adds one condition, **full**: both sides are told the same convention, plus one sentence: Results: [Handoff experiment 3: write-up](2026-11-16_handoff_experiment_3.md).  
*"Whatever else is left out, always state the accepted repair estimate, the cover limit and the policy excess."*  
Everything else is unchanged. This turns the convention into a minimal shared form: stated defaults plus required fields.

| Whose | Prediction |
| :---- | :---- |
| Rob | Gemini Flash improves the most, because it was the sender with the problem the required facts now control for. (Written before the run; retyped afterwards because a keyboard-layout slip had garbled it.) |
| Claude | At least 90% of pair runs correct overall, and fewer than 5% flagged. Wrong answers stay below 5%, mostly from the two known phrasings ("30 days late" and "Interim hire £150"). All three receivers again reach the same outcome on nearly every note. Gemini Flash's notes improve most, because its main failure in the "both" condition was leaving out the required figures. |
| Both | Solo stays at 100%, with no flags. |

**How to run it,** with handoff\_pilot\_v5.py in the Handoff folder:  
python3 handoff\_pilot\_v5.py \--hard \--words 40 \--convention full \--out results\_full.csv \--models anthropic/claude-haiku-5.5 google/gemini-3.8-flash openai/gpt-5-mini  
If the run stops, repeat the command with \--resume added.

## Further options after experiment 3

> * **Ask-back:** a receiver that flags may ask the sender one question. This would recover the remaining flagged handovers in any condition.  
> * **A fixed form:** replace free text with named fields. This would also remove the phrasing errors.  
> * **A second seed:** rerun the best condition on ten new claims to check the result holds.  
> * **Emergent conventions:** give no convention, but let the same sender and receiver work through many claims, with the receiver's flags fed back to the sender, and see whether they converge on one of their own.

## To reproduce

* **Script:** handoff\_pilot\_v4.py (md5 daeec51bd0da83c6b3988b8799f66cfe). Standard-library Python only.  
* **Claims:** the same 10 hard claims as experiment 1 (seed 1), 3 repeats, 40-word notes.  
* **Models:** anthropic/claude-haiku-5.5, google/gemini-3.8-flash and openai/gpt-5-mini, through OpenRouter (API\_KEY set in Terminal; API\_BASE defaults to https\://openrouter.ai/api/v1), each model's default sampling.  
* **Commands:** python3 handoff\_pilot\_v4.py \--hard \--words 40 \--convention receiver \--out results\_receiver.csv \--models anthropic/claude-haiku-5.5 google/gemini-3.8-flash openai/gpt-5-mini; then the same with \--convention both \--out results\_both.csv. Add \--resume if a run stops.  
* **Outputs:** results\_receiver.csv and results\_both.csv, 360 rows each; the settings column of each row records the options used. Baseline: results.csv (experiment 1). All files are in the Handoff folder on Rob's Mac (Desktop/Handoff).

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
