# Frontier rerun: assumption readback

*Run 8 December 2026. Script `handoff/handoff_frontier.py` (md5 0f7d7e8204dd5f23d1c87b35e07fad4d), which wraps `handoff_pilot_v8.py` unchanged.*

**Result.** Frontier models failed differently, not less often. Without readback, receivers mostly asked for missing facts, so only 44% of handoffs settled correctly and 5% went wrong. With assumption readback, 95% settled correctly and 1% went wrong, close to the original small-model result.

## Question

The readback experiment (November) found that when the receiver reads back the facts it relies on *and what it is assuming where the note is silent*, wrong settlements fell from 11% to 0.3% with three small models. Does that hold for frontier models?

## Design

Exactly the readback experiment's design, with only the models changed: Claude Opus 5.5, GPT-5.6 Sol and Gemini 4 Argon, at low reasoning effort, through OpenRouter. Hard claims with surprises (seed 5), 20 claims, 2 repeats, all nine sender-receiver pairs (360 handoffs), 20-word notes, convention `full_catchall`.

- **base**: convention only, plus each model solo.
- **readback**: the same notes, plus assumption readback with facts-only confirmation (`--readback assumptions --confirm facts`).

## Predictions

None were written down before this run: it was a straight replication. The plan said only that "frontier models may fail less often".

## Results

| 360 handoffs | Correct | Asked for more | Wrong |
|---|---|---|---|
| Small models, convention only (November) | 84% | 6% | 11% (39) |
| Frontier, convention only | 44% | 51% | 5% (18) |
| Frontier, plus assumption readback | 95% | 4% | 1% (4) |
| *Small models plus readback (November)* | *91%* | *9%* | *0.3% (1)* |

By receiver (correct / asked / wrong):

| Receiver | Convention only | Plus readback |
|---|---|---|
| Claude Opus 5.5 | 23 / 97 / 0 | 120 / 0 / 0 |
| GPT-5.6 Sol | 83 / 22 / 15 | 114 / 6 / 0 |
| Gemini 4 Argon | 54 / 63 / 3 | 108 / 8 / 4 |

- Solo, the models settled 119 of 120 claims correctly.
- Frontier senders left unusual facts out of 20-word notes about as often as small models did.
- All four remaining errors with readback were Gemini 4 Argon as receiver, each off by £2 to £10: arithmetic or rounding slips, not missing facts. Two came after the sender had correctly confirmed the readback.

## Caveats

- One synthetic task; 360 handoffs per condition.
- Low reasoning effort throughout; higher effort may change the balance between asking and guessing.

## To reproduce

From `handoff/`, with `API_KEY` set:

```
python3 handoff_frontier.py --check
python3 handoff_frontier.py base       # -> results_frontier_base.csv
python3 handoff_frontier.py readback   # -> results_frontier_readback.csv
```

Calls are cached in `results_frontier_calls.jsonl` (shared with the triggered-readback run); with the cache present a rerun costs nothing. Cost of both steps: $13.75.
