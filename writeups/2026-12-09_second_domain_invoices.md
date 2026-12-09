# Second domain: supplier invoices

*Run 9 December 2026. Script `handoff/handoff_quotes.py` (md5 575b8e524df17bc6305e72404b94fd67), which reruns `handoff_pilot_v5.py` (experiment 3) with a different task.*

**Result.** Experiment 3's result is not about insurance. On a task approving payment of supplier invoices, the convention plus required facts took handoffs from 15% correct to 100%, and to 96% with 12-word notes.

## Question

Every earlier experiment used motor-insurance claims. Does experiment 3 hold with a different setting and different wording?

## Design

Experiment 3 unchanged, with the same three models (Claude Haiku 5.5, Gemini 3.8 Flash, GPT-5 mini), 10 cases, 3 repeats, all nine pairs plus each model solo. The task keeps the claims structure rule for rule, so only setting and wording change:

| Claims (experiment 3) | Invoices (this run) |
|---|---|
| accepted repair estimate (one rejected) | accepted supplier quote (one rejected) |
| cover limit | purchase-order limit |
| policy excess | agreed volume discount |
| driver under 25: subtract a further 200 | goods arrived damaged: subtract a further 200 |
| reported more than 30 days late: −10% | invoiced more than 30 days after delivery: −10% |
| windscreen invoice: add in full | separate delivery charge: add in full |
| interim payment: subtract | deposit already paid: subtract |
| business use, or driver not named: pay 0 | personal purchase, or supplier not approved: pay 0 |

## Predictions (written in the script before the run)

1. With no convention, under 60% of handoffs are right. **Held** (15%).
2. With the convention and required facts at 40 words, at least 95%. **Held** (100%).
3. At 12 words, at least 90%. **Held** (96%).

## Results

| Condition | Solo | Handoffs correct | Asked | Wrong |
|---|---|---|---|---|
| No convention, 40 words | 90/90 | 40/270 (15%) | 227 | 3 |
| Convention + required facts, 40 words | 90/90 | 270/270 (100%) | 0 | 0 |
| The same, 12 words | 90/90 | 259/270 (96%) | 4 | 7 |
| *Experiment 3 on claims* | *90/90* | *30% → 100% → 98%* | | |

- Without the convention, receivers mostly asked rather than guessed; all three wrong answers were Gemini 3.8 Flash settling when the note left out the volume discount.
- At 12 words, most misses trace to GPT-5 mini as sender writing "exceeds limit" when the quote was well inside it: a false statement, which no convention catches.

## Caveats

- The structure is deliberately the same as the claims task, so this shows the result does not depend on the setting or wording, not that it holds for differently shaped tasks (see the triage write-up).

## To reproduce

```
python3 handoff_quotes.py --check
python3 handoff_quotes.py none     # -> results_quotes_none.csv
python3 handoff_quotes.py full     # -> results_quotes_full.csv
python3 handoff_quotes.py full12   # -> results_quotes_full_w12.csv
```

Calls cached in `results_quotes_calls.jsonl`. Cost: $1.20.
