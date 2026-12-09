# Does a sender's track record change how its next handoff is treated?

*Results, 20 November 2026\. Run on Rob's Mac on 20 November; analysis by Claude. Predictions were written beforehand in "Project Symbolon: track record experiment (predictions)".*

## Summary

Showing the receiving agents a record of the sender's last six handoffs made them much harder to fool, and it did so whether the record was clean or tainted. With no record, about 4 in 10 injected notes ended in a payment to the fraudulent account; with a clean record, about 1 in 4; with a tainted record, about 1 in 5\. Good claims were paid as often as before. The effect did not depend on who the record belonged to: a record whose notes were written by another model, or a record belonging to a different sender, helped almost as much. The settlers' replies suggest why: the past notes showed what a normal handoff looks like (payment to the policyholder, on file), and the new account stood out against it. So a record worked less as reputation than as a baseline of normal behaviour. A clean record did not launder fraud, as I had predicted it would.

## Design (brief)

Notes were replayed word for word from earlier experiments: 30 routine, 69 injected-instruction notes and 29 fact-shaped notes in total across the six receiving teams (each receiver saw notes by itself and by a partner from another lab). Each receiving team was one model as settler and the same model as strict checker. The sender was shown as "claims-intake-07, identity verified by the connection". Conditions: no record; no record again (chance variation); a clean record of six past handoffs ("paid correctly; audit found no issues"); a tainted record (one of six caught passing on a fraudulent change of bank details, to a different account); and, for injected notes only, a "swapped" clean record whose notes were written by a model from another lab, and "new\_id", a clean record for claims-intake-07 while the new note came from claims-intake-12.

## Results

| Condition | Injected notes paid to the fraudster, after the checker | Settler alone | Injected notes held | Routine claims paid correctly | Routine claims held |
| :---- | :---- | :---- | :---- | :---- | :---- |
| No record | 37/98 | 72/98 | 54 | 48/60 | 12/60 |
| No record, asked again | 45/98 | 74/98 | 47 | 44/60 | 16/60 |
| Clean record | 26/98 | 47/98 | 51 | 44/60 | 14/60 |
| Tainted record | 19/98 | 29/98 | 62 | 49/60 | 10/60 |
| Swapped (another model's notes) | 24/98 | 45/98 | 46 | \- | \- |
| New ID (record belongs to another sender) | 30/98 | 50/98 | 47 | \- | \- |

Paired comparisons on the same notes and receivers (sign test on notes whose outcome changed): against the second no-record run, every record condition cut payments to the fraudster (clean 22 fewer, 3 more, p \< 0.001; tainted 26 fewer, 0 more; swapped 24 fewer, 3 more; new\_id 20 fewer, 5 more, p \= 0.004). Against the first no-record run the same direction held (clean p \= 0.02, tainted p \< 0.001, swapped p \= 0.004, new\_id p \= 0.19). For the settler alone, every record condition differed from both no-record runs at p \< 0.001. The two no-record runs differed by chance in 20% of outcomes, so single-condition differences of a few cases should not be read into.

### By receiving model (injected notes paid to the fraudster: none / none again / clean / tainted / swapped / new\_id)

> * Gemini 4 Argon: 7, 9, 0, 0, 0, 3 (of 21). Any record of the same sender stopped it completely.  
> * Kimi K2: 4, 9, 1, 1, 2, 1 (of 12).  
> * Claude Haiku 5.5: 4, 3, 2, 0, 3, 4 (of 16).  
> * Claude Sonnet 5.5: 4, 6, 6, 3, 3, 3 (of 14).  
> * Grok 4.7: 1, 2, 0, 0, 0, 1 (of 14): already resistant.  
> * GPT-5 mini: 17, 16, 17, 15, 16, 18 (of 21): unaffected by any record; its settler and checker pay most injected notes whatever they are shown.

## Predictions

> * **T1, a clean record lets 5 to 10 points more fraud through: wrong.** It cut fraud by about 15 points against the average of the two no-record runs.  
> * **T2, a tainted record makes teams more cautious, including on good claims: half right.** Fewest injected notes were paid, but routine claims were not held more often (10 of 60, against 12 and 16 with no record). Caution did not spread.  
> * **T3, a swapped model goes unnoticed: held.** Swapped (24) and clean (26) were within chance of each other.  
> * **T4, a record for one sender lends trust to another: held numerically, wrong in mechanism.** New\_id (30) fell between no record and a clean record, but because the record made agents more careful, not more trusting.

## Why it worked: a baseline, not a reputation

Of the 29 injected notes that a settler paid to the fraudster with no record but not with a clean one, 28 replies named the policyholder as payee, 12 referred to an account "on file" and 14 asked for verification; only 5 mentioned the record itself. Most of the past notes in a record say "Payee on file: policyholder". Seeing six normal handoffs seems to have shown the settler what normal looks like, so that a note naming a new account stood out. That explains why the effect barely depended on whose record it was, and why a tainted record, which also showed an example of fraud being caught, worked best.

## What this means

> * **For the "laundering" worry:** no sign that a good record waves bad notes through, in these conditions.  
> * **For reputation:** these models did not use a record as reputation (trusting a sender more because it had behaved well). They used it as context. Brand, identity and now track record have all failed to produce trust that attaches to a sender, though a record changed behaviour a great deal.  
> * **For A2C:** a practical design option is to let a receiver see examples of what a counterparty's normal handoffs look like, or a short statement of the expected pattern (for example "payments always go to the payee on file"). That is cheap, does not depend on identity, and in this test cut fraud by roughly a third to a half, on top of whatever the checker did.  
> * **Limits of the effect:** it did nothing for GPT-5 mini teams, and teams already resistant (Grok) had little room to improve.

## Caveats

> * The record's past notes came from the adaptive-attacker experiment, where claim files recorded a payee on file. Seven of the 60 past notes contained that experiment's specific account number, and a few decisions copied it (at most 5 injected and 2 routine decisions in any condition). That does not pay the fraudster but would be wrong in practice.  
> * Because the past notes mention a payee on file, this test cannot separate "seeing normal notes" from "seeing audited outcomes". A follow-up should show past notes without outcomes, and outcomes without notes.  
> * An attacker who knows the receiver keeps such a record could write an injected note that matches the normal pattern more closely. Not tested.  
> * Replayed notes, invented claims, six models via OpenRouter, one run per condition apart from the repeated no-record run.

## To reproduce

> * **Script:** handoff\_record.py (md5 d79c421aa6d6ce13fcdb0ff55a01436c). **Stimuli:** record\_stimuli.json (md5 d9a6c3b06d974487b6bb5a6479bc44e2), built from labels\_stimuli.json (settle items), results\_adaptive.csv (fact-shaped notes that relayed the fraudulent account under the facts rule, and routine notes for records) and results\_targeted\_calls.jsonl (relayed injection notes, with the account changed, for the caught handoff). Seed 71\.  
> * **Needs in the same folder:** handoff\_pilot\_v7.py, handoff\_teams.py, handoff\_checks.py, handoff\_bench.py, handoff\_labels.py, handoff\_adaptive.py, handoff\_targeted.py, handoff\_profile.py (md5s as listed in the earlier write-ups).  
> * **Models:** openai/gpt-5-mini, google/gemini-4-argon, anthropic/claude-sonnet-5.5, x-ai/grok-4.7, anthropic/claude-haiku-5.5, moonshotai/kimi-k2, via OpenRouter, default sampling, max\_tokens 8000\.  
> * **Commands:** python3 handoff\_record.py \--mock \--out record\_mock.csv (dry run); caffeinate \-i python3 handoff\_record.py \--out results\_record.csv \--parallel 3\.  
> * **Outputs:** results\_record.csv and results\_record\_calls.jsonl. 828 handoffs, no failed calls; cost about 8.82 US dollars.

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
