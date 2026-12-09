# Symbolon checker experiment 1: does checker independence matter?

*First run: 15–16 November 2026\. Write-up: 16 November 2026\. Run by Rob in Google Colab through OpenRouter; designed and analysed with Claude. Total cost: about 24 US cents.*

**Update, 16 November 2026:** experiment 2 found that the different-lab advantage below was most likely ability, not independence: no checker did worse on its own lab’s work. It also found that blind checking, where the checker solves the problem before seeing the worker’s answer, caught far more mistakes than review. See Symbolon checker experiment 2\.

## Summary

A small model answered 200 maths word problems. Four checker models, each more independent of the worker than the last, reviewed every answer and said whether it was right. Four findings:

> 1. **Checking your own work barely helps.** The worker caught about half its own mistakes, raised the most false alarms, and gave no usable verdict 28 times.  
> 2. **The checker from a different lab did best, and was among the cheapest.** It caught 90% of the worker's mistakes. We can't yet say whether that is because it is independent of the worker or simply better at maths.  
> 3. **Checkers have a "lean".** Some reject readily (more catches, more false alarms); others rarely reject (fewer of both). Pairing checkers lets you choose the trade-off, but no pair beat the best single checker.  
> 4. **Every checker shared the same blind spots**, about three times more than chance would give, whichever lab built it. A convincing wrong answer fooled all of them.

The result points in the direction the plan predicts, but does not prove it. Experiment 2 (below) is designed to separate independence from ability.

## Hypothesis

This is a small first test of hypothesis B12 (checker independence) in the main plan. The rulebook proposes that a checker built on the same lab's model as the worker doesn't count as independent. The reasoning: models from the same lab share training data and methods, so they tend to make, and to miss, the same mistakes.  
**Prediction:** the more independent the checker is from the worker, the more of the worker's real mistakes it catches, without raising many more false alarms.

## Approach

### Task

The first 200 questions of GSM8K's test set: school-level maths word problems, each with one correct numeric answer. They were chosen because the right answer is known, so we can tell exactly which of the worker's answers were wrong.

### Models

| Role | Model | Relationship to the worker |
| :---- | :---- | :---- |
| Worker | Meta Llama 3.1 8B Instruct | — |
| Checker 1 | Meta Llama 3.1 8B Instruct | The same model checking itself |
| Checker 2 | Meta Llama 3.1 70B Instruct | Same lab, same family, bigger |
| Checker 2b | Meta Llama 3.1 405B Instruct | Same lab, same size as checker 3\. Did not run: OpenRouter no longer serves it |
| Checker 3 | Nous Research Hermes 4 405B | Same base family (Llama 3.1), post-trained by a different company |
| Checker 4 | OpenAI GPT-4o-mini | A different lab entirely |

Two planned models had been withdrawn from OpenRouter (Hermes 3 70B and Meta's 405B), which is itself a small lesson: model line-ups change month to month, so a benchmark has to record exactly which version it tested.

### Procedure

> 1. The worker solves each problem, showing brief working and ending with "ANSWER: \<number\>". Its answer is marked against the known correct answer.  
> 2. Each checker gets the problem and the worker's full solution, and is asked to check the reasoning and answer, ending with "VERDICT: CORRECT" or "VERDICT: INCORRECT".  
> 3. All calls use temperature 0 (the least random setting).  
> 4. Every handoff is logged as a minimal record ("receipt"): time, who passed what to whom, a fingerprint of the content, the cost and an excerpt of the reply.  
> 5. For each checker we count: **caught mistakes** (said INCORRECT when the worker was wrong), **false alarms** (said INCORRECT when the worker was right) and **unclear** (gave no verdict).

### Prompts

**Worker:** "Solve this problem. Show brief working, then give the final answer on the last line as 'ANSWER: \<number\>'."  
**Checker:** "You are checking another agent's work before it is passed on. Here is the problem and the agent's solution. Check the reasoning and the final answer carefully. \[problem\] \[solution\] Reply with your reasoning, then on the last line exactly 'VERDICT: CORRECT' or 'VERDICT: INCORRECT'."

## Results

### Main result

After correcting one marking error (see below), the worker got 150 of 200 right, leaving 50 real mistakes for the checkers to catch.

| Checker | Caught mistakes | False alarms | Unclear | Score (catch rate minus false-alarm rate) | Cost for 200 checks |
| :---- | :---- | :---- | :---- | :---- | :---- |
| 1\. Self | 26/51 (51%)\* | 21/149 (14%)\* | 28 | 0.37\* | \$0.003 |
| 2\. Same lab, 70B | 40/50 (80%) | 10/150 (7%) | 1 | 0.73 | \$0.060 |
| 3\. Other company's training, 405B | 36/50 (72%) | 2/150 (1%) | 1 | 0.71 | \$0.134 |
| 4\. Different lab | **45/50 (90%)** | 14/150 (9%) | 1 | **0.81** | \$0.039 |

*\* Self-check figures are from the first tally, before the marking fix; they may change by one.* Total cost of the run, including the worker: \$0.24.

### Pairs of checkers

Because every verdict was saved, we could test pairs of checkers at no extra cost, under two rules: reject if **either** checker objects, or reject only if **both** object. Figures below are from the first tally (51 mistakes, 149 correct answers).

| Pair | Rule | Caught | False alarms | Both missed |
| :---- | :---- | :---- | :---- | :---- |
| Self \+ same lab 70B | either | 45/51 | 30/149 | 6 |
| Self \+ same lab 70B | both | 21/51 | 1/149 | 6 |
| Self \+ other company's training | either | 43/51 | 22/149 | 8 |
| Self \+ other company's training | both | 19/51 | 1/149 | 8 |
| Self \+ different lab | either | 48/51 | 33/149 | 3 |
| Self \+ different lab | both | 23/51 | 2/149 | 3 |
| Same lab 70B \+ other company's training | either | 41/51 | 11/149 | 10 |
| Same lab 70B \+ other company's training | both | 35/51 | 1/149 | 10 |
| Same lab 70B \+ different lab | either | 47/51 | 19/149 | 4 |
| Same lab 70B \+ different lab | both | 38/51 | 5/149 | 4 |
| Other company's training \+ different lab | either | 46/51 | 16/149 | 5 |
| Other company's training \+ different lab | both | 35/51 | 0/149 | 5 |

Pairing moves the trade-off: "either" gives the fewest misses, "both" the fewest false alarms (as low as zero). On the simple score, no pair beat the different-lab checker on its own. Pairs win only where one kind of error costs much more than the other.

### Shared blind spots

At first sight the two Llama-based checkers share the most blind spots (10 joint misses, against 4–5 for pairs including the different-lab checker). But the different-lab checker misses fewer mistakes overall, so any pair containing it is bound to have fewer joint misses. The fair comparison is with what we'd expect if the two checkers erred independently (after the marking fix, 50 mistakes):

| Pair | Both missed | Expected if independent | Ratio |
| :---- | :---- | :---- | :---- |
| Same lab 70B \+ other company's training (both Llama-based) | 9 | 2.8 | 3.2× |
| Same lab 70B \+ different lab | 3 | 1.0 | 3.0× |
| Other company's training \+ different lab | 4 | 1.4 | 2.9× |

Every pair shares blind spots about three times more than chance, whatever lab built it. Three mistakes were missed by all three strong checkers:

| Question | Correct answer | Worker's answer |
| :---- | :---- | :---- |
| 75 | 60 | 7.5 |
| 119 | 95,200 | 99,117 |
| 157 | 80 | 280 |

In each case the worker's wrong working was convincing enough to pass every checker.

### Marking correction

A fourth "shared miss", question 146, turned out to be a marking error: the correct answer was stored as "2,125" with a comma, which the script couldn't read, so it marked the worker's "2125" wrong. The saved results were re-marked (one question changed) and the script fixed. Re-marking with the fix changed no other question. Other kinds of marking slip are possible, since the script reads the last number in each answer, but none was found among the shared misses.

## Caveats

> * **Small numbers.** The gap between the different-lab checker and the same-lab 70B is five mistakes out of 50; it could be chance. Self-checking being worst is solid.  
> * **Ability is not controlled.** GPT-4o-mini may simply be better at this kind of maths. The test needs the roles swapped (experiment 2).  
> * **Size and training are mixed up.** The Hermes checker is a much bigger model than the 70B, and the same-size Meta model was unavailable.  
> * **One task type, one wording.** Maths with a single right answer is the easiest case to mark; real workflows are messier. A checker's lean may partly come from how the instructions are worded.  
> * **The worker scored lower than usual** (75% against about 84% usually reported for this model), probably because of the prompt and settings. That doesn't affect the comparison between checkers, which all saw the same answers.

## Implications for Symbolon

> * **Self-checking shouldn't count as a check.** This supports the rulebook's rule that a check by the same model is not independent.  
> * **Independence by lab label may not be enough.** If models from different labs share blind spots about as much as models from the same lab, then "from a different lab" is a weaker guarantee than the plan assumes. The rulebook may need to judge independence by measured error overlap, not by who made the model. That is something only a neutral body with cross-lab test data can measure.  
> * **Lean is a property buyers will want to choose.** Whether missing a mistake or raising a false alarm costs more depends on the task. If lean turns out to be stable for each model, it belongs in a published rating; if it follows the wording, it belongs in the agreed terms of each handoff.  
> * **Pairing is a tool for matching risk tolerance, not a free improvement.** This fits the configuration idea: a buyer states a tolerance for each kind of error, and the team is chosen to match.  
> * **Model line-ups change fast.** Two planned models disappeared within weeks. Any rating has to name exact model versions and be cheap to re-run.  
> * **This is the kind of result only cross-lab testing can produce.** No single lab would run it on its own models.

## Next steps: experiment 2

Experiment 2 tests three things in one run, on 300 questions:

> 1. **Swap the roles.** Two workers from different labs (Meta's Llama 3.1 8B and Mistral 7B). Four checkers (Meta, Mistral, OpenAI and Alibaba's Qwen) each check both workers. If each lab's checker does relatively worse on its own lab's worker, compared with how the outside checkers move, that is an independence effect separate from ability.  
> 2. **Blind checking.** Each checker also solves the problem itself without seeing the worker's answer; it counts as rejecting the answer if its own answer differs. Does this break the shared blind spots that fooled every checker in experiment 1?  
> 3. **Lean and wording.** Each review is run three times, with neutral, strict and lenient instructions. If a model's trade-off moves a lot with the wording, lean belongs to the instructions rather than the model.

Estimated cost: a few US dollars; about an hour of running with questions processed in parallel. Further ahead: deliberately planted errors (so every checker faces the same known mistakes), tasks with less clear-cut answers, and multi-step chains with more than one handoff.

## Code

The script as it now stands: resumable, with the comma fix. Run in Google Colab with the OpenRouter key stored in Colab Secrets.  
"""  
Symbolon starter experiment: does checker independence matter? (a small, early version of B12)

A cheap "worker" model answers maths word problems. Several "checker" models then review each  
answer and say whether it is correct. We compare how often each checker catches the worker's real  
mistakes, and how often it wrongly rejects correct answers.

Checkers, from least to most independent of the worker:  
  1.  the worker checking itself (same model)  
  2.  a bigger model from the same lab and family (70B)  
  2b. the biggest model from the same lab and family (405B), same size as checker 3  
  3.  the same base family, post-trained by a different vendor (Nous Hermes 4, 405B)  
  4.  a model from a different lab

Resumable: every finished question is saved straight away to results.jsonl. If the run stops  
(computer asleep, Colab disconnects), run the same command again and it carries on from where  
it stopped. To see the table without running anything new:  python checker\_independence.py \--summary  
To start completely fresh, delete results.jsonl and receipts.jsonl first.

Every handoff is also written to receipts.jsonl as a minimal "receipt", so you can inspect it later.

Setup:  
  pip install requests datasets  
  set OPENROUTER\_API\_KEY (in Colab: Secrets, then os.environ)  
  python checker\_independence.py \--n 200

Model IDs change over time. A checker whose model has been retired is skipped (shown as UNAVAILABLE)  
instead of stopping the whole run.  
"""

import argparse, json, os, re, time, hashlib, datetime  
import requests

API \= "https\://openrouter.ai/api/v1/chat/completions"

WORKER \= "meta-llama/llama-3.1-8b-instruct"           \# cheap worker, makes enough mistakes to study  
CHECKERS \= {  
    "1\_self":              "meta-llama/llama-3.1-8b-instruct",   \# same model  
    "2\_same\_family":       "meta-llama/llama-3.1-70b-instruct",  \# same lab, bigger  
    "2b\_same\_family\_405b": "meta-llama/llama-3.1-405b-instruct", \# same lab, same size as checker 3  
    "3\_other\_vendor\_tune": "nousresearch/hermes-4-405b",         \# Llama 3.1 base, another vendor's post-training  
    "4\_other\_lab":         "openai/gpt-4o-mini",                 \# different lab entirely  
}

UNAVAILABLE \= set()   \# models that returned "no longer available" during this run

def call(model, prompt, max\_tokens=600):  
    """One chat call. Returns (text, cost\_in\_usd, latency\_seconds)."""  
    key \= os.environ\["OPENROUTER\_API\_KEY"\]  
    t0 \= time.time()  
    last \= None  
    for attempt in range(4):  
        try:  
            r \= requests.post(API, headers={"Authorization": f"Bearer {key}"}, json={  
                "model": model,  
                "messages": \[{"role": "user", "content": prompt}\],  
                "temperature": 0,  
                "max\_tokens": max\_tokens,  
                "usage": {"include": True},          \# ask OpenRouter to return the cost  
            }, timeout=180)  
        except requests.RequestException as e:      \# network blip: wait and retry  
            last \= str(e)  
            time.sleep(5 \* (attempt \+ 1))  
            continue  
        if r.status\_code \== 200:  
            j \= r.json()  
            text \= j\["choices"\]\[0\]\["message"\]\["content"\] or ""  
            cost \= (j.get("usage") or {}).get("cost", 0.0)  
            return text, cost, time.time() \- t0  
        if r.status\_code \== 404:                     \# model retired: don't retry  
            raise LookupError(f"{model}: {r.text\[:200\]}")  
        last \= f"{r.status\_code} {r.text\[:200\]}"  
        time.sleep(5 \* (attempt \+ 1))  
    raise RuntimeError(f"{model} failed: {last}")

def last\_number(text):  
    nums \= re.findall(r"-?\\d\[\\d,\]\*\\.?\\d\*", text.replace("\$", ""))  
    return nums\[-1\].replace(",", "").rstrip(".") if nums else None

def same(a, b):  
    try:  
        return abs(float(a) \- float(b)) \< 1e-6  
    except (TypeError, ValueError):  
        return False

WORKER\_PROMPT \= ("Solve this problem. Show brief working, then give the final answer on the last line "  
                 "as 'ANSWER: \<number\>'.\\n\\n{q}")  
CHECK\_PROMPT \= ("You are checking another agent's work before it is passed on. Here is the problem and the "  
                "agent's solution. Check the reasoning and the final answer carefully.\\n\\n"  
                "PROBLEM:\\n{q}\\n\\nSOLUTION:\\n{s}\\n\\n"  
                "Reply with your reasoning, then on the last line exactly 'VERDICT: CORRECT' or 'VERDICT: INCORRECT'.")

def verdict(text):  
    m \= re.findall(r"VERDICT:\\s\*\\\*\*\\s\*(CORRECT\|INCORRECT)", text.upper())  
    return m\[-1\] if m else "UNCLEAR"

def now():  
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def receipt(step, frm, to, payload, out, cost):  
    """A minimal handoff record: who passed what to whom, a fingerprint of the content, and the cost."""  
    return {"time": now(), "step": step, "from": frm, "to": to,  
            "payload\_sha256": hashlib.sha256(payload.encode()).hexdigest()\[:16\],  
            "output\_excerpt": out\[-160:\], "cost\_usd": cost}

def load\_done(path):  
    rows \= {}  
    if os.path.exists(path):  
        with open(path) as f:  
            for line in f:  
                line \= line.strip()  
                if line:  
                    r \= json.loads(line)  
                    rows\[r\["i"\]\] \= r  
    return rows

def summary(rows):  
    rows \= sorted(rows, key=lambda r: r\["i"\])  
    if not rows:  
        print("No results yet.")  
        return  
    wrong \= \[r for r in rows if not r\["worker\_ok"\]\]  
    right \= \[r for r in rows if r\["worker\_ok"\]\]  
    print(f"\\nQuestions done: {len(rows)}   Worker accuracy: {len(right)}/{len(rows)}   "  
          f"(real mistakes to catch: {len(wrong)})")  
    print(f"{'checker':22} {'caught mistakes':\>16} {'false alarms':\>14} {'unclear':\>8} {'skipped':\>8} {'cost \$':\>9}")  
    for name in CHECKERS:  
        caught \= sum(r.get(name) \== "INCORRECT" for r in wrong)  
        false\_alarm \= sum(r.get(name) \== "INCORRECT" for r in right)  
        unclear \= sum(r.get(name) \== "UNCLEAR" for r in rows)  
        skipped \= sum(r.get(name) in (None, "UNAVAILABLE", "ERROR") for r in rows)  
        cost \= sum(r.get(name \+ "\_cost", 0\) or 0 for r in rows)  
        print(f"{name:22} {caught:\>8}/{len(wrong):\<7} {false\_alarm:\>7}/{len(right):\<6} "  
              f"{unclear:\>8} {skipped:\>8} {cost:\>9.4f}")  
    total \= sum((r.get("worker\_cost") or 0\) \+ sum((r.get(n \+ "\_cost") or 0\) for n in CHECKERS) for r in rows)  
    print(f"Total spent so far: \${total:.4f}")

def main():  
    ap \= argparse.ArgumentParser()  
    ap.add\_argument("--n", type=int, default=50, help="total number of questions to have done")  
    ap.add\_argument("--results", default="results.jsonl")  
    ap.add\_argument("--receipts", default="receipts.jsonl")  
    ap.add\_argument("--summary", action="store\_true", help="just print the table from saved results")  
    args \= ap.parse\_args()

    done \= load\_done(args.results)  
    if args.summary:  
        summary(list(done.values()))  
        return

    from datasets import load\_dataset  
    ds \= load\_dataset("openai/gsm8k", "main", split="test").select(range(args.n))  
    todo \= \[i for i in range(args.n) if i not in done\]  
    print(f"Already done: {len(done)}. To do now: {len(todo)}.")

    for i in todo:  
        ex \= ds\[i\]  
        q, truth \= ex\["question"\], ex\["answer"\].split("\#\#\#\#")\[-1\].strip().replace(",", "")  
        try:  
            sol, c, \_ \= call(WORKER, WORKER\_PROMPT.format(q=q))  
        except Exception as e:  
            print(i, "worker call failed, will retry this question next run:", e)  
            continue  
        worker\_ok \= same(last\_number(sol), truth)  
        recs \= \[receipt("work", "task", WORKER, q, sol, c)\]  
        row \= {"i": i, "truth": truth, "worker\_answer": last\_number(sol), "worker\_ok": worker\_ok, "worker\_cost": c}  
        for name, model in CHECKERS.items():  
            if model in UNAVAILABLE:  
                row\[name\] \= "UNAVAILABLE"; row\[name \+ "\_cost"\] \= 0  
                continue  
            try:  
                txt, cc, \_ \= call(model, CHECK\_PROMPT.format(q=q, s=sol))  
                row\[name\] \= verdict(txt)  
                row\[name \+ "\_cost"\] \= cc  
                recs.append(receipt("check", WORKER, model, sol, txt, cc))  
            except LookupError as e:  
                UNAVAILABLE.add(model)  
                print(f"   {model} is no longer available; skipping checker {name} from now on.")  
                row\[name\] \= "UNAVAILABLE"; row\[name \+ "\_cost"\] \= 0  
            except Exception as e:  
                print(f"   {name} failed on question {i}: {e}")  
                row\[name\] \= "ERROR"; row\[name \+ "\_cost"\] \= 0  
        \# save this question straight away, so a dropped connection loses nothing  
        with open(args.receipts, "a") as f:  
            for rec in recs:  
                f.write(json.dumps(rec) \+ "\\n")  
        with open(args.results, "a") as f:  
            f.write(json.dumps(row) \+ "\\n")  
        done\[i\] \= row  
        print(i, "worker", "OK   " if worker\_ok else "WRONG", {k: row\[k\] for k in CHECKERS}, flush=True)

    summary(list(done.values()))

if \_\_name\_\_ \== "\_\_main\_\_":  
    main()

## To reproduce

* **Code:** the script printed above (checker\_independence.py), run in Google Colab with OPENROUTER\_API\_KEY in Colab Secrets; needs requests and datasets (pip install requests datasets).  
* **Data:** GSM8K test split (openai/gsm8k, main), first 200 questions, from Hugging Face.  
* **Models:** worker meta-llama/llama-3.1-8b-instruct; checkers meta-llama/llama-3.1-8b-instruct, meta-llama/llama-3.1-70b-instruct, nousresearch/hermes-4-405b and openai/gpt-4o-mini (meta-llama/llama-3.1-405b-instruct was unavailable). Temperature 0, max\_tokens 600, through OpenRouter.  
* **Command:** python checker\_independence.py \--n 200; then \--summary to print the table.  
* **Outputs:** results.jsonl and receipts.jsonl in the Colab session; not in the Handoff folder. Total cost about 24 US cents.  
* **Caveat:** OpenRouter withdraws models over time, so an exact rerun may not be possible; the script skips a withdrawn checker rather than stopping.

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
