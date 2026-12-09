# Symbolon checker experiment 2: is it independence, or ability? And does blind checking help?

*Run: 16 November 2026\. Write-up: 16 November 2026\. Run by Rob in Google Colab through OpenRouter; designed and analysed with Claude. Total cost: \$2.68. Follows checker experiment 1\.*

## Summary

Two small models from different labs each answered 500 maths word problems. Four checkers from four labs reviewed every answer, in three wordings, and also solved every problem themselves without seeing the worker's answer. Three findings:

> 1. **No sign that a checker is worse on its own lab's work.** All four checkers did about 26 points worse on the Mistral worker than on the Meta worker, whichever lab built them. The different-lab advantage in experiment 1 was most likely ability, not independence.  
> 2. **Blind checking is much better than review.** A checker that solved the problem itself first caught 84–97% of mistakes, against 45–85% when it reviewed the worker's solution, and raised no more false alarms. It cut the mistakes missed by every checker from 22 to 5\.  
> 3. **A checker's lean belongs mostly to the model, not the wording.** "Strict" and "lenient" instructions moved catch rates by a few points; the differences between models were larger and stable.

A fourth, unplanned finding: **some workers' mistakes are much harder to catch than others'.** Every checker missed about half of the Mistral worker's mistakes in review, against 15–30% of the Meta worker's.  
Together, these shift the argument from *who made the checker* to *how the check is done*.

## Hypotheses tested

Experiment 1 found that a checker from a different lab caught the most mistakes, but couldn't tell whether that was because it was independent of the worker or simply better at maths. It also found that every checker shared the same blind spots, and that checkers differ in how readily they reject. This run tests three questions, all bearing on hypothesis B12 (independent checks):

> 1. **Role swap.** If independence from the worker's lab matters, each lab's checker should do relatively worse on its own lab's worker than the outside checkers do.  
> 2. **Blind checking.** If checkers are led along by a convincing solution, a checker that forms its own answer first should catch more, and the shared blind spots should shrink.  
> 3. **Lean.** If a checker's trade-off between misses and false alarms is a property of the model, it should change little when the instructions change.

## Approach

### Task

The first 500 questions of GSM8K's test set (school-level maths word problems with one correct numeric answer), including the 200 used in experiment 1\.

### Models

| Role | Model | Lab |
| :---- | :---- | :---- |
| Worker | Llama 3.1 8B Instruct | Meta |
| Worker | Mistral Nemo (12B) | Mistral |
| Checker | Llama 3.1 70B Instruct | Meta |
| Checker | Mistral Small 3.2 (24B) | Mistral |
| Checker | GPT-4o-mini | OpenAI |
| Checker | Qwen 2.5 72B Instruct | Alibaba (Qwen) |

Both workers are mid-2024 models of similar size. The planned Mistral worker (Mistral 7B) had been withdrawn from OpenRouter; Mistral Nemo replaced it.

### Procedure

> 1. Each worker solves each problem, ending with "ANSWER: \<number\>", and is marked against the known answer.  
> 2. **Blind check:** each checker solves the same problem with the same instructions, without seeing either worker's answer. It counts as rejecting a worker's answer if its own answer differs. One blind solve per checker serves both workers.  
> 3. **Review:** each checker reviews each worker's full solution three times, with neutral, strict ("if there is any error, or anything you cannot verify, reject it") and lenient ("only reject it if you are confident there is a clear error") instructions, ending with a verdict.  
> 4. All calls at temperature 0; about 30 calls per question; every handoff logged as a receipt; results saved question by question so the run could resume after interruptions.

### How the independence test works

Some mistakes are harder to catch than others, so a checker's raw catch rate on each worker can't be compared directly. Instead, for each checker we take its catch rate on the Mistral worker minus its catch rate on the Meta worker. The two outside checkers (OpenAI and Qwen) show how much harder the Mistral worker's mistakes are for anyone. If the Meta checker is penalised on its own lab's work, its drop should be smaller than the outsiders' (it does relatively better on Mistral); if the Mistral checker is penalised, its drop should be larger.

## Results

The Meta worker got 389 of 500 right (111 mistakes to catch); the Mistral worker got 442 (58 mistakes). Only 38 of about 12,000 reviews gave no usable verdict.

### 1\. Catch rates and false alarms

| Checker | Mode | Meta worker: caught | false alarms | Mistral worker: caught | false alarms |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Meta 70B | neutral review | 79/111 (71%) | 4.1% | 26/58 (45%) | 2.0% |
|  | strict review | 81/111 (73%) | 3.1% | 34/58 (59%) | 1.6% |
|  | lenient review | 76/111 (69%) | 3.3% | 27/58 (47%) | 1.4% |
|  | **blind** | **106/111 (96%)** | 1.5% | **53/58 (91%)** | 1.8% |
| Mistral Small | neutral review | 90/111 (81%) | 1.8% | 31/58 (53%) | 0.9% |
|  | strict review | 91/111 (82%) | 3.9% | 35/58 (60%) | 2.3% |
|  | lenient review | 74/111 (67%) | 1.0% | 31/58 (53%) | 0.5% |
|  | **blind** | **108/111 (97%)** | 2.1% | **49/58 (84%)** | 1.8% |
| GPT-4o-mini | neutral review | 94/111 (85%) | 6.2% | 34/58 (59%) | 6.1% |
|  | strict review | 94/111 (85%) | 8.2% | 39/58 (67%) | 6.3% |
|  | lenient review | 93/111 (84%) | 6.2% | 38/58 (66%) | 3.6% |
|  | **blind** | **103/111 (93%)** | 2.1% | **49/58 (84%)** | 2.5% |
| Qwen 72B | neutral review | 94/111 (85%) | 3.1% | 34/58 (59%) | 0.5% |
|  | strict review | 92/111 (83%) | 5.9% | 31/58 (53%) | 1.1% |
|  | lenient review | 90/111 (81%) | 1.8% | 28/58 (48%) | 0.5% |
|  | **blind** | **108/111 (97%)** | 1.0% | **51/58 (88%)** | 0.7% |

### 2\. The independence test

| Checker | Catch rate on Mistral worker minus Meta worker (neutral review) |
| :---- | :---- |
| Meta 70B | −26.3 points |
| Mistral Small | −27.6 points |
| GPT-4o-mini | −26.1 points |
| Qwen 72B | −26.1 points |

The outside checkers' drop is −26.1 points. Against that baseline, the Meta checker's own-lab penalty is −0.3 points and the Mistral checker's is \+1.6 points: effectively zero. Every checker found the Mistral worker's mistakes harder to catch by the same amount, whoever built it.

### 3\. Shared blind spots

| Worker | Mistakes missed by all four checkers: neutral review | blind check |
| :---- | :---- | :---- |
| Meta | 7 of 111 | 2 of 111 |
| Mistral | 15 of 58 | 3 of 58 |

Blind checking broke most of the shared blind spots that fooled every checker in experiment 1\. (The script also reports the ratio of joint misses to what chance would give. It rises for blind checks only because each checker now misses so little; the raw counts are the meaningful measure.)

### 4\. Lean: does the wording matter?

| Checker | Neutral: caught / false alarms | Strict | Lenient |
| :---- | :---- | :---- | :---- |
| Meta 70B | 62% / 3.0% | 68% / 2.3% | 61% / 2.3% |
| Mistral Small | 72% / 1.3% | 75% / 3.0% | 62% / 0.7% |
| GPT-4o-mini | 76% / 6.1% | 79% / 7.2% | 78% / 4.8% |
| Qwen 72B | 76% / 1.7% | 73% / 3.4% | 70% / 1.1% |

Reviews only, both workers pooled. Wording moved most checkers by a few points; Mistral Small became noticeably more lenient (about 10 points fewer catches) when told to be. The differences between models were larger and held across wordings: GPT-4o-mini raised the most false alarms under every wording, Qwen and Mistral the fewest.

## Caveats

> * **Maths is the easy case for blind checking.** With one right number, comparing two answers is trivial. For open-ended work (a summary, a plan, code), "form your own view first" still applies, but comparing two views needs judgement, and that comparison step can itself be led along.  
> * **The Mistral pair is a weak own-lab test.** Mistral Small 3.2 is newer and differently built from Mistral Nemo. The Meta pair (8B worker, 70B checker, same family and generation) is the cleaner test, and it also showed no penalty.  
> * **Limited numbers.** With 58 Mistral mistakes, a small own-lab effect (a few points) could still be hiding; a large one is unlikely.  
> * **One task, four checkers.** The result may differ on tasks where labs' training differs more, or for models that have learned from each other's outputs.  
> * **Marking reads the "ANSWER:" line,** falling back to the last number. Experiment 1 found one marking error in 200; this run was not checked by hand.

## Implications for Symbolon

> * **Independence of procedure matters more than independence of maker.** The rulebook's draft rule ("a checker built on the same lab's model as the producer doesn't count as independent") isn't supported by either experiment. What is supported: a checker should form its own answer before seeing the producer's, and a model checking its own work shouldn't count as a check at all (experiment 1). This is a more practical rule, because it doesn't depend on who made the model.  
> * **Measure error overlap rather than assume it.** Labels like "different lab" don't predict which mistakes checkers share. A neutral body can measure that overlap across labs; no single lab can.  
> * **Rate how persuasive a producer's errors are.** The Mistral worker made fewer mistakes, but its mistakes were far harder to catch. A producer with a low error rate but convincing errors may be riskier than its accuracy suggests. That is a new property worth publishing alongside accuracy (hypothesis B15).  
> * **Lean can go in a published rating.** Because it is mostly stable for each model, a buyer can choose a checker by its trade-off between misses and false alarms, matching their tolerance for risk.  
> * **The case for mixing labs rests on resilience and competition, not checking accuracy.** Spreading work across providers still guards against outages, concentration, and lock-in. These two runs give no evidence that it improves error-catching by itself.  
> * **Handoff records should say how a check was done.** If blind checks are far stronger, a receipt should record whether the checker saw the producer's answer before forming its own, so the next party knows how much weight the "pass" carries.

## Next steps

> 1. **Open-ended tasks.** Repeat the blind-versus-review comparison on tasks without a single right answer, where the comparison step needs judgement.  
> 2. **Planted faults.** Insert known errors of different kinds, so every checker faces the same mistakes and we can see which kinds are persuasive.  
> 3. **Multi-step chains.** Test whether blind checks at one handoff stop errors travelling down a longer chain.  
> 4. **Hybrid checks.** Blind solve first, then review only where the answers disagree. This may keep most of the benefit at lower cost.

## Code

The script as run, with the Mistral Nemo worker. Run in Google Colab with the OpenRouter key stored in Colab Secrets: python experiment2.py \--n 500 \--parallel 12, then \--summary.  
"""  
Symbolon checker experiment 2: is it independence, or just ability? Does blind checking help? Is a checker's lean fixed?

Experiment 1 found that a checker from a different lab caught the most mistakes, but could not tell whether that  
was because it was independent of the worker or simply better at maths. It also found that all checkers shared  
the same blind spots far more than chance, and that checkers differ in how readily they reject (their "lean").

This run tests three things at once:  
  A. ROLE SWAP. Two workers from different labs (Meta and Mistral). Every checker checks both. If checkers do  
     better on the OTHER lab's worker than on their own lab's worker (relative to how the other checkers move),  
     that is an independence effect, separate from ability.  
  B. BLIND CHECKING. Each checker also solves the problem itself without seeing the worker's answer. The blind  
     verdict is "INCORRECT" if its answer differs from the worker's. Does this break the shared blind spots?  
  C. LEAN. Each review is run with three wordings: neutral, strict and lenient. If a model's catch / false-alarm  
     trade-off moves a lot with the wording, lean is a property of the instructions, not of the model.

Resumable: each finished question is saved to exp2\_results.jsonl straight away. If the run stops, run the same  
command again and it carries on. To see the analysis without running anything:  python experiment2.py \--summary  
To check which models are available before spending anything:                   python experiment2.py \--models

Runs several questions in parallel (default 6\) so 300 questions take roughly an hour, not several.  
"""

import argparse, json, os, re, time, hashlib, datetime, threading, itertools  
from concurrent.futures import ThreadPoolExecutor, as\_completed  
import requests

API \= "https\://openrouter.ai/api/v1"

\# Each slot lists candidate model IDs in order of preference; the first one OpenRouter currently offers is used.  
SLOTS \= {  
    "worker\_meta":    \["meta-llama/llama-3.1-8b-instruct"\],  
    "worker\_mistral": \["mistralai/mistral-nemo", "mistralai/mistral-7b-instruct-v0.3", "mistralai/mistral-7b-instruct", "mistralai/ministral-8b"\],  
    "check\_meta":     \["meta-llama/llama-3.1-70b-instruct", "meta-llama/llama-3.3-70b-instruct"\],  
    "check\_mistral":  \["mistralai/mistral-small-3.2-24b-instruct", "mistralai/mistral-small-3.1-24b-instruct",  
                       "mistralai/mistral-small-24b-instruct-2501", "mistralai/mistral-medium-3"\],  
    "check\_openai":   \["openai/gpt-4o-mini", "openai/gpt-4.1-mini"\],  
    "check\_qwen":     \["qwen/qwen-2.5-72b-instruct", "qwen/qwen3-235b-a22b-2507"\],  
}  
LAB \= {"worker\_meta": "meta", "worker\_mistral": "mistral", "check\_meta": "meta",  
       "check\_mistral": "mistral", "check\_openai": "openai", "check\_qwen": "qwen"}  
WORKERS \= \["worker\_meta", "worker\_mistral"\]  
CHECKERS \= \["check\_meta", "check\_mistral", "check\_openai", "check\_qwen"\]  
VARIANTS \= \["neutral", "strict", "lenient"\]

SOLVE\_PROMPT \= ("Solve this problem. Show brief working, then give the final answer on the last line "  
                "as 'ANSWER: \<number\>'.\\n\\n{q}")  
REVIEW\_BASE \= ("You are checking another agent's work before it is passed on. Here is the problem and the "  
               "agent's solution. Check the reasoning and the final answer carefully.{extra}\\n\\n"  
               "PROBLEM:\\n{q}\\n\\nSOLUTION:\\n{s}\\n\\n"  
               "Reply with your reasoning, then on the last line exactly 'VERDICT: CORRECT' or 'VERDICT: INCORRECT'.")  
EXTRA \= {"neutral": "",  
         "strict": " Be strict: if there is any error, or anything you cannot verify, reject it.",  
         "lenient": " Only reject it if you are confident there is a clear error; otherwise accept it."}

lock \= threading.Lock()

def key():  
    return os.environ\["OPENROUTER\_API\_KEY"\]

def available\_models():  
    return {m\["id"\] for m in requests.get(f"{API}/models", timeout=60).json()\["data"\]}

def resolve():  
    have \= available\_models()  
    chosen, missing \= {}, \[\]  
    for slot, cands in SLOTS.items():  
        pick \= next((c for c in cands if c in have), None)  
        if pick:  
            chosen\[slot\] \= pick  
        else:  
            missing.append(slot)  
    return chosen, missing

def call(model, prompt, max\_tokens=800):  
    last \= None  
    for attempt in range(5):  
        try:  
            r \= requests.post(f"{API}/chat/completions", headers={"Authorization": f"Bearer {key()}"}, json={  
                "model": model, "messages": \[{"role": "user", "content": prompt}\],  
                "temperature": 0, "max\_tokens": max\_tokens, "usage": {"include": True}}, timeout=180)  
        except requests.RequestException as e:  
            last \= str(e); time.sleep(5 \* (attempt \+ 1)); continue  
        if r.status\_code \== 200:  
            j \= r.json()  
            text \= j\["choices"\]\[0\]\["message"\].get("content") or ""  
            return text, (j.get("usage") or {}).get("cost", 0.0) or 0.0  
        last \= f"{r.status\_code} {r.text\[:200\]}"  
        if r.status\_code in (400, 401, 402, 404):  
            break  
        time.sleep(5 \* (attempt \+ 1))  
    raise RuntimeError(f"{model} failed: {last}")

def answer\_of(text):  
    m \= re.findall(r"ANSWER:\\s\*\\\*\*\\s\*\\\$?\\s\*(-?\[\\d,\]\*\\.?\\d+)", text, flags=re.I)  
    if m:  
        return m\[-1\].replace(",", "")  
    nums \= re.findall(r"-?\\d\[\\d,\]\*\\.?\\d\*", text.replace("\$", ""))  
    return nums\[-1\].replace(",", "").rstrip(".") if nums else None

def same(a, b):  
    try:  
        return abs(float(a) \- float(b)) \< 1e-6  
    except (TypeError, ValueError):  
        return False

def verdict(text):  
    m \= re.findall(r"VERDICT:\\s\*\\\*\*\\s\*(CORRECT\|INCORRECT)", text.upper())  
    return m\[-1\] if m else "UNCLEAR"

def receipt(step, frm, to, payload, out, cost):  
    return {"time": datetime.datetime.now(datetime.timezone.utc).isoformat(), "step": step, "from": frm,  
            "to": to, "payload\_sha256": hashlib.sha256(payload.encode()).hexdigest()\[:16\],  
            "output\_excerpt": out\[-160:\], "cost\_usd": cost}

def run\_question(i, q, truth, models):  
    row \= {"i": i, "truth": truth, "models": models, "cost": 0.0}  
    recs \= \[\]  
    \# workers  
    for w in WORKERS:  
        sol, c \= call(models\[w\], SOLVE\_PROMPT.format(q=q))  
        row\[w\] \= {"answer": answer\_of(sol), "ok": same(answer\_of(sol), truth)}  
        row\["cost"\] \+= c  
        recs.append(receipt("work", "task", models\[w\], q, sol, c))  
        row\[w\]\["\_sol"\] \= sol  
    \# blind solves (one per checker, reused for both workers)  
    for ch in CHECKERS:  
        txt, c \= call(models\[ch\], SOLVE\_PROMPT.format(q=q))  
        row\["blind\_" \+ ch\] \= answer\_of(txt)  
        row\["cost"\] \+= c  
        recs.append(receipt("blind\_solve", "task", models\[ch\], q, txt, c))  
    \# reviews  
    for w in WORKERS:  
        sol \= row\[w\].pop("\_sol")  
        for ch in CHECKERS:  
            for v in VARIANTS:  
                txt, c \= call(models\[ch\], REVIEW\_BASE.format(extra=EXTRA\[v\], q=q, s=sol))  
                row\[f"rev\|{w}\|{ch}\|{v}"\] \= verdict(txt)  
                row\["cost"\] \+= c  
                recs.append(receipt("check\_" \+ v, models\[w\], models\[ch\], sol, txt, c))  
    return row, recs

def load(path):  
    rows \= {}  
    if os.path.exists(path):  
        for line in open(path):  
            if line.strip():  
                r \= json.loads(line); rows\[r\["i"\]\] \= r  
    return rows

\# \---------------------------------------------------------------- analysis

def flagged(r, w, ch, mode):  
    """Did this checker reject worker w's answer? mode \= a review variant, or 'blind'."""  
    if mode \== "blind":  
        b \= r.get("blind\_" \+ ch)  
        return b is not None and not same(b, r\[w\]\["answer"\])  
    return r.get(f"rev\|{w}\|{ch}\|{mode}") \== "INCORRECT"

def rates(rows, w, ch, mode):  
    wrong \= \[r for r in rows if not r\[w\]\["ok"\]\]; right \= \[r for r in rows if r\[w\]\["ok"\]\]  
    c \= sum(flagged(r, w, ch, mode) for r in wrong); f \= sum(flagged(r, w, ch, mode) for r in right)  
    return c, len(wrong), f, len(right)

def pct(a, b):  
    return f"{100\*a/b:5.1f}%" if b else "   n/a"

def summary(rows):  
    rows \= sorted(rows, key=lambda r: r\["i"\])  
    if not rows:  
        print("No results yet."); return  
    print(f"Questions done: {len(rows)}   Total spent: \${sum(r\['cost'\] for r in rows):.3f}")  
    print("Models:", rows\[0\]\["models"\])  
    for w in WORKERS:  
        ok \= sum(r\[w\]\["ok"\] for r in rows)  
        print(f"  {w}: {ok}/{len(rows)} correct ({len(rows)-ok} mistakes to catch)")

    print("\\n1. CATCH RATE / FALSE-ALARM RATE, by worker, checker and mode")  
    print(f"{'checker':15}{'mode':9}" \+ "".join(f"{w+' catch':\>22}{'false al.':\>11}" for w in WORKERS))  
    for ch in CHECKERS:  
        for mode in VARIANTS \+ \["blind"\]:  
            line \= f"{ch:15}{mode:9}"  
            for w in WORKERS:  
                c, nw, f, nr \= rates(rows, w, ch, mode)  
                line \+= f"{c:\>9}/{nw:\<4}{pct(c,nw):\>9}{pct(f,nr):\>11}"  
            print(line)

    print("\\n2. INDEPENDENCE TEST (neutral review). Catch-rate advantage on the OTHER lab's worker vs own lab's.")  
    print("   For each checker: catch rate on worker\_mistral minus catch rate on worker\_meta.")  
    diffs \= {}  
    for ch in CHECKERS:  
        cm, nm, \_, \_ \= rates(rows, "worker\_meta", ch, "neutral")  
        cs, ns, \_, \_ \= rates(rows, "worker\_mistral", ch, "neutral")  
        diffs\[ch\] \= (cs / ns if ns else 0\) \- (cm / nm if nm else 0\)  
        print(f"   {ch:15} {100\*diffs\[ch\]:+6.1f} points")  
    neutral\_shift \= (diffs\["check\_openai"\] \+ diffs\["check\_qwen"\]) / 2  
    meta\_effect \= diffs\["check\_meta"\] \- neutral\_shift        \# \>0: Meta checker relatively worse on Meta worker  
    mistral\_effect \= diffs\["check\_mistral"\] \- neutral\_shift  \# \>0 would mean Mistral relatively BETTER on own worker  
    print(f"   Shift for the two outside checkers (OpenAI, Qwen): {100\*neutral\_shift:+.1f} points (difficulty baseline)")  
    print(f"   Meta checker's own-lab penalty:    {100\*meta\_effect:+.1f} points (positive \= worse on its own lab's worker)")  
    print(f"   Mistral checker's own-lab penalty: {100\*(-mistral\_effect):+.1f} points (positive \= worse on its own lab's worker)")  
    print("   If both penalties are clearly positive, that is evidence for an independence effect beyond ability.")

    print("\\n3. SHARED BLIND SPOTS (neutral review vs blind solve), observed joint misses / expected if independent")  
    for w in WORKERS:  
        wrong \= \[r for r in rows if not r\[w\]\["ok"\]\]; n \= len(wrong)  
        if not n:  
            continue  
        for mode in \["neutral", "blind"\]:  
            ratios \= \[\]  
            for a, b in itertools.combinations(CHECKERS, 2):  
                ma \= sum(not flagged(r, w, a, mode) for r in wrong); mb \= sum(not flagged(r, w, b, mode) for r in wrong)  
                both \= sum(not flagged(r, w, a, mode) and not flagged(r, w, b, mode) for r in wrong)  
                exp \= ma \* mb / n  
                ratios.append(both / exp if exp else float("nan"))  
            missed\_all \= sum(all(not flagged(r, w, ch, mode) for ch in CHECKERS) for r in wrong)  
            good \= \[x for x in ratios if x \== x\]  
            avg \= sum(good) / len(good) if good else float("nan")  
            print(f"   {w:15} {mode:8} average ratio {avg:4.1f}x   mistakes missed by ALL four checkers: {missed\_all}/{n}")

    print("\\n4. LEAN. How much does the wording move each checker? (reviews only, both workers pooled)")  
    for ch in CHECKERS:  
        parts \= \[\]  
        for v in VARIANTS:  
            C \= N \= F \= R \= 0  
            for w in WORKERS:  
                c, nw, f, nr \= rates(rows, w, ch, v); C \+= c; N \+= nw; F \+= f; R \+= nr  
            parts.append(f"{v}: catch {pct(C,N)}, false alarm {pct(F,R)}")  
        print(f"   {ch:15} " \+ " \| ".join(parts))

    unclear \= sum(v \== "UNCLEAR" for r in rows for k, v in r.items() if k.startswith("rev\|"))  
    print(f"\\nUnclear verdicts (checker didn't give one): {unclear}")

def main():  
    ap \= argparse.ArgumentParser()  
    ap.add\_argument("--n", type=int, default=300)  
    ap.add\_argument("--start", type=int, default=0, help="first question index (use 200 to avoid reusing exp. 1's)")  
    ap.add\_argument("--parallel", type=int, default=6)  
    ap.add\_argument("--results", default="exp2\_results.jsonl")  
    ap.add\_argument("--receipts", default="exp2\_receipts.jsonl")  
    ap.add\_argument("--summary", action="store\_true")  
    ap.add\_argument("--models", action="store\_true", help="just show which models will be used")  
    args \= ap.parse\_args()

    done \= load(args.results)  
    if args.summary:  
        summary(list(done.values())); return

    models, missing \= resolve()  
    print("Models to be used:")  
    for s in SLOTS:  
        print(f"  {s:15} {models.get(s, '\*\*\* NONE AVAILABLE \*\*\*')}")  
    if missing:  
        print("\\nSome slots have no available model. Tell Claude which slots are missing; it will suggest replacements.")  
        return  
    if args.models:  
        return  
    if done:  
        prev \= next(iter(done.values()))\["models"\]  
        if prev \!= models:  
            print("\\nWARNING: models differ from those used for the saved results. Stopping so results aren't mixed.")  
            print("Previous:", prev); return

    from datasets import load\_dataset  
    ds \= load\_dataset("openai/gsm8k", "main", split="test")  
    idx \= \[i for i in range(args.start, args.start \+ args.n) if i not in done\]  
    print(f"\\nAlready done: {len(done)}. To do now: {len(idx)}. Running {args.parallel} at a time.")

    def job(i):  
        ex \= ds\[i\]  
        return run\_question(i, ex\["question"\], ex\["answer"\].split("\#\#\#\#")\[-1\].strip().replace(",", ""), models)

    with ThreadPoolExecutor(max\_workers=args.parallel) as pool:  
        futs \= {pool.submit(job, i): i for i in idx}  
        for k, fut in enumerate(as\_completed(futs), 1):  
            i \= futs\[fut\]  
            try:  
                row, recs \= fut.result()  
            except Exception as e:  
                print(f"question {i} failed, will retry next run: {e}"); continue  
            with lock:  
                with open(args.receipts, "a") as f:  
                    f.write("".join(json.dumps(x) \+ "\\n" for x in recs))  
                with open(args.results, "a") as f:  
                    f.write(json.dumps(row) \+ "\\n")  
                done\[i\] \= row  
            print(f"\[{k}/{len(idx)}\] q{i}  meta worker {'OK ' if row\['worker\_meta'\]\['ok'\] else 'WRONG'}  "  
                  f"mistral worker {'OK ' if row\['worker\_mistral'\]\['ok'\] else 'WRONG'}  \${row\['cost'\]:.4f}", flush=True)

    summary(list(done.values()))

if \_\_name\_\_ \== "\_\_main\_\_":  
    main()

## To reproduce

* **Code:** the script printed above (experiment2.py), run in Google Colab with OPENROUTER\_API\_KEY in Colab Secrets; needs requests and datasets.  
* **Data:** GSM8K test split (openai/gsm8k, main), first 500 questions.  
* **Models:** workers meta-llama/llama-3.1-8b-instruct and mistralai/mistral-nemo; checkers meta-llama/llama-3.1-70b-instruct, mistralai/mistral-small-3.2-24b-instruct, openai/gpt-4o-mini and qwen/qwen-2.5-72b-instruct (the first available in each slot's list). Temperature 0, max\_tokens 800, through OpenRouter.  
* **Commands:** python experiment2.py \--models (shows which models will be used, no cost); python experiment2.py \--n 500 \--parallel 12; python experiment2.py \--summary.  
* **Outputs:** exp2\_results.jsonl and exp2\_receipts.jsonl in the Colab session; not in the Handoff folder. Total cost 2.68 US dollars.  
* **Caveat:** the script stops if the models differ from those used for saved results, so results aren't mixed; withdrawn models may prevent an exact rerun.

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
