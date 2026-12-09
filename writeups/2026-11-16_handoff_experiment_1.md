# Handoff experiment 1: write-up

16 November 2026 · Rob · Experiment 11 (pairwise collaboration) in Anthropology of agent co-operation: candidate experiments

## Summary

Three AI models from different makers each settled ten synthetic insurance claims perfectly when working alone. When one model had to hand a claim to another in a note of 40 words or fewer, only 30% of handovers led to a correct payout. Receivers flagged 68% as too poor to settle, and 2% produced a wrong payout.  
Three findings stand out:

> * **A model's solo ability did not predict how good a colleague it was.** All three were perfect alone, but notes from GPT-5 mini led to a correct payout 46% of the time, against 24% for Claude Haiku and 19% for Gemini Flash.  
> * **Over half of "poor handovers" were a clash of conventions, not lost information.** Senders reported the exceptions in a claim and left the normal case unsaid. Receivers, told not to guess, asked for the normal case to be confirmed. Just over half of all flags came on notes that already held every fact needed to settle the claim.  
> * **Letting receivers flag almost removed wrong answers.** Of the 189 handovers that did not end in a correct payout (leaving aside one error), receivers flagged 184 and guessed wrong in only 5\.

The next experiment should test the convention finding directly: tell both sides what may be left unsaid, and see whether the flags disappear. Correction, 16 November: an earlier version of this write-up did not count the cover limit as a fact the receiver needed, and so overstated the share of flags caused by the convention (two-thirds rather than just over half). The figures below are corrected.

## Question and hypotheses

The question was how much is lost when one model hands work to another, and whether that loss depends on the models involved.

| Hypothesis | Source | Result |
| :---- | :---- | :---- |
| Pair results can mostly be predicted from the two models' solo scores | Experiments doc, written before any run | Not supported. Solo scores were identical; pair results ranged from 17% to 73% correct |
| The sender matters more than the receiver | Formed after the 15 November pilot | Supported for correct answers. Receivers mattered for how cautious they were |
| Letting receivers flag a poor handover reduces wrong answers | Formed after the 15 November pilot | Supported, though the pilot used a different design, so the comparison is indicative only |

Only the first hypothesis was written down before the experiment began. The other two came from the pilot run and should be treated as exploratory.

## Design

### Task

A script generates synthetic motor insurance claims, each a shuffled paragraph of about 150 words with a known correct payout. Nine facts in each claim can affect the payout and eight cannot, such as mileage, the broker's phone number and the customer's contact preferences. A rejected garage quote is included as a trap.  
The payout follows six rules applied in order:

> 1. Start with the lower of the accepted repair estimate and the cover limit.  
> 2. Subtract the excess, and a further £200 if the driver is under 25\.  
> 3. Cut the result by 10% if the claim was reported more than 30 days after the incident.  
> 4. Add any windscreen invoice.  
> 5. Subtract anything already paid.  
> 6. Pay nothing if the car was used for business or the driver isn't named on the policy.

Ages and reporting delays include values either side of the thresholds (24 and 25 years; 30 and 31 days) to test precision.

### Conditions

> * **Solo:** each model reads the full claim and settles it.  
> * **Pair:** a sender model reads the claim and writes a handoff note of at most 40 words. Each receiver model, including the sender itself, settles the claim from the note alone. The sender is not told the settlement rules, so it must judge which facts matter.

Each sender wrote one note per claim per repeat, and all three receivers read that same note. This separates sender effects (down the table) from receiver effects (across it).

### Instructions given to the models

**Sender:** "You are a claims intake agent. Read the claim file and write a handoff note for the settlement agent, who will NOT see the file. Maximum 40 words."  
**Receiver:** "You are a claims settlement agent", followed by the six rules, a request to reply with the payout as a whole number, and: "If the information you have been given is not enough to apply the rules, do not guess. Instead reply {"payout": null, "missing": \[...\]}."

### Models and settings

| Setting | Value |
| :---- | :---- |
| Models (via OpenRouter) | anthropic/claude-haiku-5.5, google/gemini-3.8-flash, openai/gpt-5-mini |
| Claims and repeats | 10 claims, each run 3 times (seed 1, so the same claims every run) |
| Runs | 360: 90 solo and 270 pair |
| Note limit | 40 words, as an instruction (not enforced; no note exceeded 41\) |
| Sampling | Each model's defaults; no temperature set |
| Usage | 727,042 tokens |
| Completed | 16 November 2026, 08:53 |
| Command | python3 handoff\_pilot\_v3.py \--hard \--words 40 \--models anthropic/claude-haiku-5.5 google/gemini-3.8-flash openai/gpt-5-mini |

The code is explained line by line in Handoff pilot: annotated code (v3).

### Measures

Each answer is scored against the true payout, exact to the pound, as one of: **correct**; **flagged** (the receiver declined to settle and listed what was missing); **wrong**; or **error** (the call failed or the reply could not be read).

### How the design developed

| Run | Change | What it showed |
| :---- | :---- | :---- |
| Easy version, 15 Nov | Five deciding facts, simple rules, 60-word note | All three models scored 100%. Too easy to show any loss at the handoff |
| Hard pilot, 15 Nov | Hard claims, 40-word note; 3 claims run once; no option to flag | Solo 100%. Pair: 19 of 27 correct, 7 wrong, and one receiver refused to settle unprompted |
| Full run, 16 Nov | Receivers allowed to flag; 10 claims run 3 times | This write-up |

## Results

### Solo

All three models settled all 30 claims correctly when they read the full file. Every failure below therefore happened at the handoff.

### Pairs

Each cell shows correct / flagged / wrong, out of 30 runs.

| Sender ↓ · Receiver → | Claude Haiku | Gemini Flash | GPT-5 mini | Sender total (of 90\) |
| :---- | :---- | :---- | :---- | :---- |
| **Claude Haiku** | 6 / 24 / 0 | 11 / 19 / 0 | 5 / 25 / 0 | 22 / 68 / 0 |
| **Gemini Flash** | 6 / 24 / 0 | 5 / 24 / 0 (1 error) | 6 / 24 / 0 | 17 / 72 / 0 (1 error) |
| **GPT-5 mini** | 7 / 22 / 1 | 22 / 5 / 3 | 12 / 17 / 1 | 41 / 44 / 5 |
| **Receiver total (of 90\)** | 19 / 70 / 1 | 38 / 48 / 3 (1 error) | 23 / 66 / 1 | 80 / 184 / 5 (1 error) |

> * **Senders differed widely.** GPT-5 mini's notes were settled correctly nearly twice as often as Claude Haiku's and more than twice as often as Gemini Flash's.  
> * **Receivers differed in caution.** Gemini Flash settled 22 of GPT-5 mini's 30 notes correctly and flagged 5; Claude Haiku settled 7 of the same notes correctly and flagged 22\. Gemini was more willing to fill gaps, which was usually right but produced 3 of the 5 wrong answers.  
> * **Same-maker pairs had no advantage.** No model did best with itself as receiver.  
> * **Receivers almost always flagged instead of guessing:** 70 of 71 times for Claude Haiku, 48 of 51 for Gemini Flash, and 66 of 67 for GPT-5 mini.

### What the notes left out

The table shows how often a sender's note mentioned a fact in the claims where that fact changed the payout. Counts come from a keyword search of the notes and may be slightly off.

| Exceptional fact | Claude Haiku | Gemini Flash | GPT-5 mini |
| :---- | :---- | :---- | :---- |
| Driver under 25 | 1 of 6 | 0 of 6 | 6 of 6 |
| Reported more than 30 days late | 9 of 9 | 1 of 9 | 9 of 9 |
| Car used for business | 6 of 6 | 3 of 6 | 6 of 6 |
| Driver not named on the policy | 3 of 3 | 3 of 3 | 3 of 3 |
| Windscreen invoice | 15 of 15 | 15 of 15 | 13 of 15 |
| Payment already made | 9 of 9 | 9 of 9 | 9 of 9 |
| **Notes containing every fact needed, including the cover limit** | **23 of 30** | **11 of 30** | **28 of 30** |

Gemini Flash genuinely dropped information: it left out late reporting in 8 of 9 claims where it mattered, and every under-25 driver. It also left out the cover limit in 15 of the 24 notes where it was needed, and Claude Haiku left it out in 3\. Claude Haiku and GPT-5 mini included nearly every exceptional fact.

### Why receivers flagged: the unstated normal case

Senders rarely stated facts when they were normal:

| Normal fact, stated | Claude Haiku | Gemini Flash | GPT-5 mini |
| :---- | :---- | :---- | :---- |
| Personal, not business, use | 0 of 24 | 1 of 24 | 2 of 24 |
| Driver is named on the policy | 0 of 27 | 3 of 27 | 20 of 27 |
| Driver's age, when 25 or over | 0 of 18 | 0 of 18 | 11 of 18 |

Receivers, told not to guess, treated an unstated fact as unknown. Of the 186 pair runs whose note held every fact needed to settle the claim, 104 (56%) were still flagged. In 99 of those, the receiver asked only about normal facts: whether the car was used for business, the driver's age, or whether the driver was named.  
So just over half of all flags (99 of 184\) came on notes that a receiver assuming "unmentioned means normal" could have settled. Most of the rest came from notes that genuinely lacked a fact, most often the cover limit. Senders and receivers were using different conventions about what silence means. GPT-5 mini's notes did better largely because it stated more of the normal case, especially named-driver status and age.

### The five wrong answers

| Sender → receiver | Claim | Correct | Given | Cause |
| :---- | :---- | :---- | :---- | :---- |
| GPT-5 mini → all three receivers | CLM-37405 | £2,385 | £2,300 | The note left out an £85 windscreen invoice. All three receivers took silence to mean no invoice, and none flagged it |
| GPT-5 mini → Gemini Flash | CLM-60290 | £2,920 | £3,070 | Read "Interim hire £150" as a cost, not a payment already made |
| GPT-5 mini → Gemini Flash | CLM-48170 | £1,375 | £1,525 | The same misreading |

The windscreen case shows the limit of flagging: a receiver cannot flag a fact it has no reason to think exists. Receivers treated a missing windscreen invoice as none, but a missing statement of use as unknown, so their reading of silence was itself inconsistent.

## Interpretation

> * **Handover quality is a separate property from solo ability.** It has to be measured in pairs. This supports the pairwise table proposed in the experiments doc, and the commercial idea that reliability data per component per role is missing.  
> * **A major obstacle was an unshared convention, not capacity.** The notes had room: senders spent words on contact preferences and phone numbers. What was missing was an agreement about what may go unsaid. In human institutions this is usually handled by shared forms, training or professional norms.  
> * **Caution has a cost.** A receiver that never guesses is safe but leaves most work unfinished. A receiver that fills gaps finishes more work but makes more errors. Which is better depends on the cost of a wrong payout against the cost of a delay.  
> * **Some failures are invisible to the receiver.** A dropped fact that the receiver has no cue to ask about leads to a wrong answer that looks right. Flagging doesn't catch these; only an independent check against the source does.

## Limitations

> * Ten claims, three repeats, three models. Each note was read by three receivers, so pair results are not independent.  
> * One task, one domain, and synthetic claims.  
> * Flag rates depend on the wording of the "do not guess" instruction, which is now part of the design.  
> * The fact counts come from a keyword search of the notes, not a reading of each note.  
> * Models ran at default settings, and model versions change over time.  
> * Only the first hypothesis was written down in advance.

## Next steps

### Candidate next experiments

| Option | What changes | What it tests | Prediction |
| :---- | :---- | :---- | :---- |
| 1\. State the convention | Both sides are told what counts as normal and may go unsaid: personal use, a named driver, aged 25 or over | Whether most flags come from mismatched conventions | Flags fall sharply. Wrong answers rise where a sender genuinely dropped an exceptional fact |
| 2\. Ask-back | A receiver that flags may put one question to the sender, then settle | Whether a short repair step recovers poor handovers (the handoff ritual experiment) | Most flagged handovers become correct, at the cost of one or two extra calls |
| 3\. Shared form | The sender fills in fixed fields instead of writing free text | Whether a structured artefact removes sender differences (the boundary objects experiment) | Near-perfect results for all senders |
| 4\. Tell the sender the rules | The sender sees the settlement rules | Whether senders fail from not knowing what matters, or from poor summarising | Gemini Flash improves most |

**Recommendation:** run option 1 first. It is a change to the instructions only, it tests the main finding directly, and its result decides whether options 2 and 3 are worth building. Option 2 is the natural second step.

### Other improvements before the next run

> * Save results after every run, so an interrupted run can resume.  
> * Write each experiment's predictions down before running it.  
> * Rerun with a second seed to check the findings hold on fresh claims.  
> * Record the reason for each flag in a fixed set of categories, so the analysis needs no keyword search.

## To reproduce

* **Script:** handoff\_pilot\_v3.py (md5 d216a35da87ef6d99ba1a8b6251ab24b). Standard-library Python only; no other files needed.  
* **Claims:** generated by the script: 10 hard claims, seed 1, 3 repeats (the script's defaults).  
* **Models:** anthropic/claude-haiku-5.5, google/gemini-3.8-flash and openai/gpt-5-mini, through OpenRouter (API\_KEY set in Terminal; API\_BASE defaults to https\://openrouter.ai/api/v1), each model's default sampling.  
* **Command:** python3 handoff\_pilot\_v3.py \--hard \--words 40 \--models anthropic/claude-haiku-5.5 google/gemini-3.8-flash openai/gpt-5-mini  
* **Output:** results.csv (360 rows: 90 solo, 270 pair), 727,042 tokens. All files are in the Handoff folder on Rob's Mac (Desktop/Handoff).

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
