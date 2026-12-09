# Readback triggered only when it matters

*Run 8–9 December 2026. Script `handoff/handoff_triggered.py` (md5 a3f8609bba8285bc38ae4687c62334bf).*

**Result.** A receiver's confidence is no guide to when to read back: every wrong answer from the frontier models came with a confidence of 80 or more. Readback on request fixed the requests but none of the confident wrong guesses. A stakes threshold helped a little; readback on every handoff worked best.

## Question

Readback costs three extra calls per handoff. Can it be kept for the handoffs that need it?

## Design

Uses the two frontier runs (`results_frontier_base.csv`, `results_frontier_readback.csv`) and one new call per handoff. When a trigger fires, the handoff takes its outcome from the readback run (same note, same models); when it doesn't, it takes the receiver's own answer.

- **on request**: read back when the receiver says the note is not enough. Free, from the two runs.
- **stakes**: on request, or when the receiver's payout is at or above £2,000, £3,000 or £4,000. Free.
- **confidence**: the receiver settles from the note and gives its confidence (0 to 100); read back when it is below 50, 70, 80 or 90, or on request. 360 new calls.

## Predictions (written in the script before the confidence calls)

1. On request keeps every wrong settlement from guessing receivers (18 of 360). **Held** (20 wrong; the two extra are readback-run slips).
2. Stakes alone does no better than on request at the same readback rate. **Not tested cleanly**: stakes thresholds read back more often.
3. Confidence below 80 catches more than half the wrong settlements while reading back fewer than two thirds. **Failed.**

## Results

| Trigger | Read back | Correct | Wrong |
|---|---|---|---|
| Never | 0% | 44% | 18 (5.0%) |
| Only when the receiver asks | 51% | 92% | 20 (5.6%) |
| Asks, or payout ≥ £2,000 | 69% | 93% | 13 (3.6%) |
| Always | 100% | 95% | 4 (1.1%) |

With the receiver asked for its confidence (which changed its behaviour slightly: 60% asked):

| Trigger | Read back | Wrong |
|---|---|---|
| Only when the receiver asks | 60% | 20 (5.6%) |
| Asks, or confidence < 90 | 62% | 18 (5.0%) |

GPT-5.6 Sol's 14 wrong answers all had confidence 100; Gemini 4 Argon's 3 had a median of 85. No wrong answer scored below 80.

## Caveats

- One task and three models; the confidence prompt itself changed how often receivers asked.
- Stakes is measured on the receiver's own proposed payout, which a real system would know.

## To reproduce

```
python3 handoff_triggered.py free
python3 handoff_triggered.py confidence   # -> results_triggered_confidence.csv
```

Needs the two frontier results files and `results_frontier_calls.jsonl`. Cost of the confidence calls: $1.82.
