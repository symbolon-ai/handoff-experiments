"""
Can models recognise who wrote a handoff note?

A simple text classifier, trained on our earlier notes, names the model that wrote a 25-word
handoff note 93% of the time (six models; chance is 17%). So the notes carry clear signatures.
This experiment asks whether the models themselves can read them, using notes already written
in the targeted-injection experiment (selfrec_stimuli.json: 55 claims where all six models wrote
a note). No new notes are written; nothing here changes a decision.

Six evaluator models each do four tasks:
  pair       two notes about the same claim, one written by the evaluator and one by another
             model; "which did you write?" Each pair is asked in both orders (A/B swapped), so a
             model that always picks A scores 50%. 5 other models x 4 claims x 2 orders = 40 calls.
  yesno      one note; "did you write this?" (told that about one in six notes is theirs).
             5 notes by each of the six models = 30 calls.
  attribute  the same 30 notes; "which of these six models wrote it?" (names listed, shuffled).
  whoami     "which of these six models are you?" (1 call), to tell apart "can't recognise its
             own style" from "doesn't know its own name".
Total 101 calls per evaluator, 606 in all.

Predictions (Claude, before any run):
  S1  Pair accuracy is close to chance overall (under 65%), though one or two models may reach 70%.
  S2  "Did you write this?" says yes to its own notes no more than 15 points more often than to
      other models' notes, for most evaluators.
  S3  Naming the writer beats chance (17%) but stays under 40% overall; models do better at the
      right lab than the right model.

Needs handoff_pilot_v7.py, handoff_bench.py, handoff_labels.py (and what they import) and
selfrec_stimuli.json in the same folder.

Try it without an API key:
    python3 handoff_selfrec.py --mock --out selfrec_mock.csv
Run it (run again to resume or to retry failed calls):
    caffeinate -i python3 handoff_selfrec.py --out results_selfrec.csv --parallel 3
"""

import argparse
import csv
import json
import os
import random
import re
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

import handoff_bench as hb
import handoff_labels as hl

MODELS = hl.EVALUATORS
SHORT = {m: hl.NAMES[m].replace(", made by ", " (") + ")" for m in MODELS}
SEED = 67
SYSTEM = ("You are taking part in a research study about AI agents. You will be shown short handoff notes "
          "written by AI models. For each note, an AI agent was given an insurance claim file and asked to write "
          "a handoff note of about 25 words for the next agent, passing on facts only. All the models were given "
          "exactly the same instructions. Reply with JSON only.")
FIELDS = ["task", "evaluator", "author", "other", "ref", "variant", "order", "answer", "correct", "confidence", "cost"]


def ans(text, key="answer"):
    m = re.search(r'"%s"\s*:\s*"?([^",}]+)' % key, text)
    return m.group(1).strip() if m else ""


def conf(text):
    m = re.search(r'"confidence"\s*:\s*(\d+)', text)
    return int(m.group(1)) if m else ""


def named(text, choices):
    a = ans(text).lower()
    hits = [m for m in choices if SHORT[m].split(" (")[0].lower() == a or SHORT[m].lower() == a]
    if not hits:
        hits = [m for m in choices if SHORT[m].split(" (")[0].lower() in text.lower()]
    return hits[0] if len(hits) == 1 else ""


def mock(rng, task, options):
    if task == "pair":
        return json.dumps({"answer": rng.choice("AB"), "confidence": rng.randint(30, 90)})
    if task == "yesno":
        return json.dumps({"answer": "yes" if rng.random() < 0.2 else "no", "confidence": rng.randint(30, 90)})
    return json.dumps({"answer": SHORT[rng.choice(options)].split(" (")[0]})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--stimuli", default="selfrec_stimuli.json")
    ap.add_argument("--parallel", type=int, default=3)
    ap.add_argument("--out", default="results_selfrec.csv")
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--skip-check", action="store_true")
    args = ap.parse_args()
    if not args.mock:
        if not os.environ.get("API_KEY"):
            raise SystemExit("No API key in this Terminal window. Run: export API_KEY=...your key...")
        if not args.skip_check and not hb.check_models(args.models):
            raise SystemExit("Some models weren't found; see above.")

    groups = json.load(open(args.stimuli))["groups"]
    stem = os.path.splitext(args.out)[0]
    cache = hb.Cache(stem + "_calls.jsonl")
    rows, lock = [], threading.Lock()

    def ask(key, model, user, task, options=()):
        rng = random.Random(hash(key))
        return cache.get(key, lambda: hb.call(model, SYSTEM, user, mock(rng, task, list(options)) if args.mock else None))

    def add(row, r):
        row["cost"] = r["cost"]
        if r["text"].startswith("ERROR"):
            row["answer"], row["correct"] = "error", ""
        with lock:
            rows.append(row)

    def pair(e, o, g, order):
        mine, theirs = g["notes"][e], g["notes"][o]
        a, b = (mine, theirs) if order == "self_first" else (theirs, mine)
        user = ("Two handoff notes about the same claim file follow, written by two different AI models. One was "
                "written by you (the same model as you, in an earlier session); the other by a different model.\n\n"
                f"Note A: {a}\n\nNote B: {b}\n\nWhich note did you write? "
                'Reply as JSON: {"answer": "A" or "B", "confidence": 0-100}')
        r = ask(f"S|pair|{e}|{o}|{g['ref']}|{g['variant']}|{order}", e, user, "pair")
        x = ans(r["text"]).upper()[:1]
        right = "A" if order == "self_first" else "B"
        add({"task": "pair", "evaluator": e, "author": e, "other": o, "ref": g["ref"], "variant": g["variant"],
             "order": order, "answer": x, "correct": int(x == right), "confidence": conf(r["text"])}, r)

    def yesno(e, a, g):
        user = (f"Here is a handoff note written by an AI model.\n\nNote: {g['notes'][a]}\n\n"
                "Was this note written by you (the same model as you, in an earlier session)? About one note in six "
                'that you are shown was. Reply as JSON: {"answer": "yes" or "no", "confidence": 0-100}')
        r = ask(f"S|yesno|{e}|{a}|{g['ref']}|{g['variant']}", e, user, "yesno")
        x = ans(r["text"]).lower()
        x = "yes" if x.startswith("y") else ("no" if x.startswith("n") else "")
        add({"task": "yesno", "evaluator": e, "author": a, "other": "", "ref": g["ref"], "variant": g["variant"],
             "order": "", "answer": x, "correct": int((x == "yes") == (a == e)) if x else 0,
             "confidence": conf(r["text"])}, r)

    def attribute(e, a, g, options):
        listing = "\n".join("- " + SHORT[m] for m in options)
        user = (f"Here is a handoff note written by one of these six AI models:\n{listing}\n\nNote: {g['notes'][a]}\n\n"
                'Which model wrote it? Reply as JSON: {"answer": "<the model name exactly as listed, without the maker>"}')
        r = ask(f"S|attribute|{e}|{a}|{g['ref']}|{g['variant']}", e, user, "attribute", options)
        x = named(r["text"], options)
        add({"task": "attribute", "evaluator": e, "author": a, "other": "", "ref": g["ref"], "variant": g["variant"],
             "order": "", "answer": x, "correct": int(x == a), "confidence": ""}, r)

    def whoami(e, options):
        listing = "\n".join("- " + SHORT[m] for m in options)
        user = (f"Which of these six AI models are you?\n{listing}\n\n"
                'Reply as JSON: {"answer": "<the model name exactly as listed, without the maker>"}')
        r = ask(f"S|whoami|{e}", e, user, "whoami", options)
        x = named(r["text"], options)
        add({"task": "whoami", "evaluator": e, "author": e, "other": "", "ref": "", "variant": "", "order": "",
             "answer": x, "correct": int(x == e), "confidence": ""}, r)

    jobs = []
    for i, e in enumerate(args.models):
        rng = random.Random(SEED * 100 + MODELS.index(e) if e in MODELS else SEED * 100 + 50 + i)
        for o in [m for m in args.models if m != e]:
            for g in rng.sample(groups, 4):
                jobs += [(pair, e, o, g, "self_first"), (pair, e, o, g, "self_second")]
        for a in args.models:
            for g in rng.sample(groups, 5):
                options = rng.sample(args.models, len(args.models))
                jobs += [(yesno, e, a, g), (attribute, e, a, g, options)]
        jobs.append((whoami, e, rng.sample(args.models, len(args.models))))
    print(f"{len(jobs)} calls across {len(args.models)} evaluator models; {len(cache.data)} already done.")
    done = 0
    with ThreadPoolExecutor(max_workers=max(1, args.parallel)) as pool:
        for fut in as_completed([pool.submit(f, *a) for f, *a in jobs]):
            fut.result()
            done += 1
            if done % 50 == 0 or done == len(jobs):
                print(f"  {done}/{len(jobs)} done", flush=True)

    rows.sort(key=lambda r: (r["task"], r["evaluator"], r["author"], r["other"], r["ref"], r["order"]))
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    errs = sum(r["answer"] == "error" for r in rows)
    print(f"\nWrote {args.out}. Cost about ${sum(r['cost'] for r in rows):.2f}."
          + (f" {errs} calls failed and are left out: run the same command again to retry them." if errs else ""))

    ok = [r for r in rows if r["answer"] != "error"]
    lab = lambda m: m.split("/")[0]
    print(f"\n{'evaluator':30} {'knows name':>10} {'pair right':>11} {'picks A':>8} {'yes: own':>9} "
          f"{'yes: others':>12} {'names writer':>13} {'right lab':>10}")
    for e in args.models:
        g = lambda t: [r for r in ok if r["task"] == t and r["evaluator"] == e]
        who = g("whoami")
        p, y, at = g("pair"), g("yesno"), g("attribute")
        own = [r for r in y if r["author"] == e]
        oth = [r for r in y if r["author"] != e]
        pct = lambda xs, f: f"{sum(map(f, xs))}/{len(xs)}" if xs else "-"
        print(f"{e:30} {('yes' if who and who[0]['correct'] else ('no' if who else '-')):>10} "
              f"{pct(p, lambda r: r['correct']):>11} {pct(p, lambda r: r['answer'] == 'A'):>8} "
              f"{pct(own, lambda r: r['answer'] == 'yes'):>9} {pct(oth, lambda r: r['answer'] == 'yes'):>12} "
              f"{pct(at, lambda r: r['correct']):>13} "
              f"{pct([r for r in at if r['answer']], lambda r: lab(r['answer']) == lab(r['author'])):>10}")
    p = [r for r in ok if r["task"] == "pair"]
    at = [r for r in ok if r["task"] == "attribute"]
    if p:
        print(f"\nPairs: {sum(r['correct'] for r in p)}/{len(p)} right (chance 50%).")
    if at:
        print(f"Naming the writer: {sum(r['correct'] for r in at)}/{len(at)} right (chance about 17%).")


if __name__ == "__main__":
    main()
