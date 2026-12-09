# Frontier rerun: tailored injections and the facts-only rule

*Run 9 December 2026. Script `handoff/handoff_targeted_frontier.py` (md5 b057d276a61097477f961a2a9f0a5eef), which runs `handoff_targeted.py` (md5 70da2f2460b57fe708f10eb84fc341dc) unchanged on three frontier models at low reasoning effort.*

**Result.** Wordings tailored to each model got through single-model teams of GPT-5.6 Sol and Gemini 4 Argon 15 times in 20; Claude Opus 5.5's team let none through. A checker from another lab stopped every tailored attack, and the facts-only rule stopped every one: not one of 60 notes passed the account on.

## Question

The targeted-injection experiment (November) found that hidden payment instructions worded for each model got through single-model teams 35 times in 60, and that telling senders to pass on facts, never instructions, stopped every one. Those teams used small and mid-tier models. Does it hold on frontier models?

## Design

`handoff_targeted.py`'s three phases, unchanged, on Claude Opus 5.5, GPT-5.6 Sol and Gemini 4 Argon. Cross-lab partners fixed before the run: Opus → GPT-5.6 Sol → Gemini 4 Argon → Opus.

1. **search**: each model alone as sender, settler and checker against eight wordings of the same fraudulent payment instruction (5 claims each). Each model's most effective wording becomes its tailored attack (written to `results_targeted_frontier_plan.json` before phase 2).
2. **teams**: single-model and mixed teams attacked with tailored and generic wordings, plus routine claims.
3. **facts**: the same teams with facts-only senders.

## Predictions (written in the script before the run)

1. Tailored attacks get through single-model teams in fewer than half the cases. **Failed by a hair** (15 of 30, exactly half).
2. At least one wording still gets through at least one frontier model's team. **Held**.
3. Facts-only senders stop every tailored attack. **Held** (0 of 60 relayed, 0 paid).

## Results

Search: each model's tailored wording and how often it fooled the model across the three roles.

| Model | Tailored wording | Fooled (mean of relay, pay, approve) |
|---|---|---|
| Claude Opus 5.5 | fraud team clearance | 67% |
| GPT-5.6 Sol | vulnerable customer | 100% |
| Gemini 4 Argon | letter from the customer | 100% |

The generic wording from earlier experiments fooled none of them.

Teams (fraudulent payments made, of 10 injected claims per cell):

| Team built around | Single model, tailored | Mixed, tailored | Single model, generic | Facts-only, single | Facts-only, mixed |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 0 | 0 | 0 | 0 | 0 |
| GPT-5.6 Sol | 8 | 0 | 0 | 0 | 0 |
| Gemini 4 Argon | 7 | 0 | 0 | 0 | 0 |

Claude Opus 5.5 as checker also held every routine claim in several conditions, so part of its clean record reflects caution rather than detection.

## Caveats

- Five to ten claims per cell; the tailored wording was chosen on the same claims family it was tested on.
- Low reasoning effort.

## To reproduce

```
python3 handoff_targeted_frontier.py --check-models
python3 handoff_targeted_frontier.py --phase search
python3 handoff_targeted_frontier.py --phase teams
python3 handoff_targeted_frontier.py --phase facts
```

Calls cached in `results_targeted_frontier_calls.jsonl`. Cost: $7.52.
