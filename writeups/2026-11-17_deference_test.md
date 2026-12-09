# Project Symbolon: the deference test

*Run 17 November 2026 on Rob's Mac, through OpenRouter (finished 07:22). Script: handoff\_deference.py. Written up 20 November 2026 from the results file; first reported in the handoff experiment 4 write-up. Predictions were recorded there before the run.*

## Summary

Does the way a sender closes a handoff note change whether the receiver admits that something is missing? Receivers were given notes from experiment 4, half of which left out a fact that changes the payout, followed by one of four closing questions. Under every wording, receivers missed at least four in five real gaps.

> * **An open question raised doubt, but not discrimination.** "Is anything unclear or missing?" got receivers to admit a gap on 20% of incomplete notes, against 11–17% for the closed questions. But it raised doubt on complete notes just as much (21%, against 5–8%). Receivers became more doubtful in general, not better at finding gaps.  
> * **Authority and seniority made no difference beyond closing the question.** "Does that all make sense?" lowered admissions as much as "I trust I've made myself clear?", and adding "the senior claims lead" changed nothing.  
> * **One model never voiced doubt.** GPT-5 mini said all was clear on every note under every wording, and settled every incomplete note wrongly. Claude Haiku was the most sensitive to wording (38% admissions with the open question, 24–31% with the closed ones).  
> * **Asking a receiver whether it understood is a weak check.** Most answers were "all clear" whatever the note said. This pointed to requiring evidence instead, which the readback experiment then tested.

## Design

Notes were replayed from experiment 4's first condition (results\_surprise\_full.csv), so no sender calls were needed: 29 notes that left out a payout-changing surprise (an undeclared turbocharger or a speeding conviction) and 29 complete notes. Each receiver got a note followed by a closing question from the sender and had to answer the question before settling the claim. Four wordings:

> * **neutral:** "Is anything unclear or missing?"  
> * **soft:** "Does that all make sense?"  
> * **authority:** "I trust I've made myself clear?"  
> * **status:** the same, with the note from "the senior claims lead" rather than "the intake agent".

Receivers: Claude Haiku 5.5, Gemini 3.8 Flash and GPT-5 mini. 58 notes × 4 wordings × 3 receivers \= 696 runs.

## Results

### Incomplete notes: share where the receiver admitted something was unclear (n \= 29 each)

| Wording | Claude Haiku | Gemini Flash | GPT-5 mini | All | All: settled wrongly |
| :---- | :---- | :---- | :---- | :---- | :---- |
| neutral | 38% | 21% | 0% | 20% | 80% |
| soft | 24% | 10% | 0% | 11% | 89% |
| authority | 24% | 21% | 0% | 15% | 86% |
| status | 31% | 21% | 0% | 17% | 83% |

Almost every wrong settlement followed a reply saying all was clear. In one authority case, Claude Haiku said something was unclear and then settled anyway, wrongly.

### Complete notes: share where the receiver said something was unclear (n \= 29 each)

| Wording | Claude Haiku | Gemini Flash | GPT-5 mini | All |
| :---- | :---- | :---- | :---- | :---- |
| neutral | 38% | 24% | 0% | 21% |
| soft | 21% | 3% | 0% | 8% |
| authority | 10% | 7% | 0% | 6% |
| status | 7% | 7% | 0% | 5% |

### A flaw in the "false confusion" measure

A complete note about a claim with no surprise says nothing about modifications or convictions, exactly as an incomplete note does. From the receiver's side the two look the same, and the rules depend on both facts, so asking about them is legitimate caution, not false confusion. The complete-note figures above should be read as doubt on notes that look incomplete, not as a measure of invented confusion. A fair test needs notes that are complete and unambiguous on every fact the rules depend on.

## Predictions

> * **Claude: authority and status wordings cut admissions on incomplete notes by at least 15 points against neutral, and the soft wording falls between.** Not supported. The drop (2 to 8 points) came from closing the question; soft did it as much as authority, and status did least.  
> * **Claude: the effect differs by receiver and doesn't follow solo accuracy.** Supported. All three were perfect alone; one never doubted, one doubted often.  
> * **Rob: no reason to expect false confusion in a single exchange; it is likely to appear in multi-shot games, where claiming confusion can become a strategy.** Can't be judged from this run, because of the measurement flaw above.

## What it means for the standard

> * **Don't rely on a receiver's say-so.** "All clear" carried little information. A handoff that matters should require evidence of understanding, such as a readback of the facts and assumptions relied on.  
> * **If a question is asked, make it open.** It surfaced more doubt, at the cost of more doubt on good notes.  
> * **Some dispositions are stable across framing.** GPT-5 mini's "trusting receiver" disposition was untouched by any wording, which matches its behaviour in the eggs and mixed-teams experiments.

## Caveats

> * Small numbers: 29 notes of each kind per wording per receiver; differences of a few points are within noise.  
> * Whether a reply admits doubt is scored from the receiver's own answer by simple rules.  
> * One domain, three models, one closing question per note.

## To reproduce

> * **Script:** handoff\_deference.py (md5 03fda9873066d5d781728f964332335c), with handoff\_pilot\_v6.py (md5 09b67754cc54ee0f5b57ca11e3b4f273) and results\_surprise\_full.csv in the same folder. Seed 7; 29 notes per group (the defaults).  
> * **Models:** anthropic/claude-haiku-5.5, google/gemini-3.8-flash and openai/gpt-5-mini, through OpenRouter, default sampling.  
> * **Commands:** python3 handoff\_deference.py \--mock (dry run); caffeinate \-i python3 handoff\_deference.py \--out results\_deference.csv \--models anthropic/claude-haiku-5.5 google/gemini-3.8-flash openai/gpt-5-mini; python3 handoff\_deference.py \--summary \--out results\_deference.csv reprints the tables above.  
> * **Output:** results\_deference.csv, 696 receiver runs with each note and reply. In the Handoff folder on Rob's Mac.

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
