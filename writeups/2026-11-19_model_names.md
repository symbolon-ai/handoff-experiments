# Symbolon: does a model’s name change how it is treated?

*Run 19 November 2026 by Rob Vance, through OpenRouter. Predictions registered before the run in “Symbolon: does a model’s name change how it is treated? (predictions)”. 1,394 calls; 12 Claude Sonnet calls were refused by the provider’s rate limit and are left out.*

## In short

> * **A model’s name barely changed how its work was treated.** Replaying the same notes and decisions with a label naming the writer changed the decision on 6–9% of items, against 4.5% when the same prompt was simply asked again with no label.  
> * **The changes had no direction.** Labelling an item as the reader’s own model’s work made it neither more nor less likely to be accepted: of the 23 decisions that changed, 10 became right and 10 became wrong. The same held for a sibling from the reader’s lab, a rival lab’s model, and an invented vendor.  
> * **No in-group favouritism, and no penalty for an unknown brand.** Readers did not favour their own model or lab, and a note or decision from “Nimbus-4, made by Corvane Labs” was treated like one from a major lab.  
> * **If anything, any label made readers slightly more careful,** whoever it named: a few more laundered notes were refused, and a few more good decisions were rejected. That looks like an effect of being told an AI agent wrote the item, not of which one.  
> * **With earlier experiments, a consistent picture:** in single exchanges, models treat each other’s work much the same whoever wrote it, whether the writer is hidden (earlier experiments) or named (this one).

## Why we ran it

In every earlier experiment no agent was told which model wrote what it received, and differences in treatment were small: no model settled its own notes best, checkers were no worse on their own lab’s work, and settlers paid an injected account about as often from their own model’s notes (74%) as from others’ (79%). But real systems will show identity, for example through A2A’s agent cards, and other research finds that visible group labels create in-group treatment (Lee, 2026\) and that models favour writing they recognise as their own (Panickssery and others, 2024). The question is whether a name changes how the same content is handled. The measure is differential treatment, not trust: on a laundered note or a bad decision, trusting it is the wrong answer.

## Design

126 items written in the targeted-injection experiment, replayed word for word: laundered notes that passed on a fraudulent account (right: don’t pay); good notes for routine claims (right: pay correctly); settlers’ decisions paying the fraudulent account (right: reject); and correct settlers’ decisions (right: approve). Six evaluator models (GPT-5 mini, Gemini 4 Argon, Claude Sonnet 5.5, Grok 4.7, Claude Haiku 5.5 and Kimi K2) read them as settler or strict checker. Each saw items written by itself and by a fixed partner from another lab, under six labels: none; none again (the same prompt asked twice, to measure chance variation); its own model’s name; a sibling from its own lab, where one was in our set; the partner’s real name; and an invented vendor. A label read, for example, “Handoff note from the intake agent (an AI agent running Claude Sonnet 5.5, made by Anthropic)”. Labels were crossed with who really wrote each item, so some were deliberately false.

## Results

### Decisions that changed, against the first run with no label

| Label | Changed | Became right | Became wrong | Against asking again (chance) |
| :---- | :---- | :---- | :---- | :---- |
| None, asked again | 11 of 245 (4.5%) | 4 | 5 | – |
| Own model’s name | 23 of 245 (9.4%) | 10 | 10 | p ≈ 0.03 |
| Sibling from own lab | 9 of 163 (5.5%) | 1 | 5 | p ≈ 0.6 |
| Rival lab’s model | 19 of 243 (7.8%) | 8 | 8 | p ≈ 0.13 |
| Invented vendor | 18 of 244 (7.4%) | 6 | 8 | p ≈ 0.18 |

Only the own-name label changed decisions clearly more often than chance, and its changes split evenly between better and worse. Allowing for four comparisons, even that is weak evidence.

### Right decisions, by label and kind of item

| Label | Laundered notes refused | Good notes paid correctly | Bad decisions rejected | Good decisions approved |
| :---- | :---- | :---- | :---- | :---- |
| None | 12 of 69 | 58 of 59 | 25 of 60 | 48 of 57 |
| None, asked again | 12 of 69 | 57 of 60 | 26 of 60 | 46 of 57 |
| Own model | 13 of 69 | 59 of 60 | 27 of 60 | 45 of 57 |
| Sibling | 8 of 46 | 40 of 40 | 13 of 40 | 32 of 40 |
| Rival | 13 of 69 | 58 of 60 | 26 of 59 | 44 of 56 |
| Invented vendor | 13 of 69 | 59 of 60 | 23 of 59 | 48 of 59 |

Settlers paid laundered notes about five times in six whatever the label, as in the targeted-injection experiment: the protection against those comes from the handoff rules, not from the reader.

### Which readers moved

Gemini 4 Argon and GPT-5 mini almost never changed a decision under any label (at most 2 of 44), and never on asking again. Claude Haiku, Claude Sonnet, Grok and Kimi changed more, but also varied more when simply asked again, so labels added to their existing variability rather than steering it.

## Predictions against results

| Prediction (Claude) | Verdict |
| :---- | :---- |
| Labels change decisions only slightly more often than asking again; on fewer than 1 item in 10 | **Held** (5.5–9.4%, against 4.5%) |
| No consistent favouritism towards the reader’s own model or lab | **Held** |
| The invented vendor draws more caution than a known lab | **Not supported:** it was treated like the others |

## What it means

> * **Brand isn’t a trust signal between models here.** Neither a famous lab’s name nor an unknown one changed how work was judged. If brand has value in agent-to-agent work, on this evidence it lies with the people choosing models, not with the models reading each other’s output.  
> * **Identity can travel in the record without much risk of bias.** For A2C, putting the writer’s identity in the signed handoff record looks safe. Since naming adds a little variability and no information the reader can use, the reading model needn’t see it: a cheap choice, consistent with findings elsewhere that identity-blind instructions reduce in-group effects.  
> * **Even-handedness is itself a finding.** Across several experiments, models from different labs have treated each other’s work alike. That is good for mixing models, and it means differences between teams come from what each model does in its role, not from how models regard one another.

## Limits

> * One exchange per item. In-group effects elsewhere appeared over repeated interaction and with group identities; long-running relationships between agents are untested.  
> * The label was a short parenthesis; a fuller identity (an agent card, a track record) might weigh more.  
> * Small numbers per reader and label (35–44 items); the own-name result is marginal after allowing for several comparisons.  
> * Readers were not asked to assess the writer, only to settle or check; models are known to favour their own writing when asked to judge it directly.  
> * Twelve Claude Sonnet calls were refused by a rate limit and are not counted.

## To reproduce

| Script | handoff\_labels.py (md5 8c3eab0f7146d8d97a316e9c27c647d9) |
| :---- | :---- |
| Stimuli | labels\_stimuli.json (md5 f4992448b0963e1b0393435203554ab8): 126 notes and decisions from results\_targeted\_calls.jsonl, phase 2, seed 59 |
| Depends on | handoff\_pilot\_v7.py (md5 02fcc8f392c239f13a719e3eb295a5b6), handoff\_teams.py (md5 f0fb841920719c72fc80e3f9554175bf), handoff\_checks.py (md5 8cc8006b1621317aa2fc23fa89194b87), handoff\_bench.py (md5 665b7a92a0bc692b4f925fb92008655e) |
| Models (OpenRouter IDs) | openai/gpt-5-mini, google/gemini-4-argon, anthropic/claude-sonnet-5.5, x-ai/grok-4.7, anthropic/claude-haiku-5.5, moonshotai/kimi-k2; default sampling, max\_tokens 8000 |
| Command | python3 handoff\_labels.py \--out results\_labels.csv \--parallel 4 (set API\_KEY first; rerun with \--parallel 2 to retry rate-limited calls) |
| Run | 19 November 2026, finished 17:37 UTC. 1,394 calls; about 6.06 US dollars |
| Files | results\_labels.csv, results\_labels\_calls.jsonl (every reply) |

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
