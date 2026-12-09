"""
Triggered readback: can readback be kept for the handoffs that need it, and keep most of the gain?

The frontier rerun (handoff_frontier.py) ran every handoff twice: once with the convention only, and
once with assumption readback. Readback took wrong settlements from 5% to 1%, but it costs three
extra calls per handoff. A real system would read back only when it seems worth it. This script
tests three triggers, using the two frontier runs and one new set of calls:

  on request   readback only when the receiver says the note is not enough (it replies with
               "payout": null). Free: worked out from the two runs already made.
  stakes       readback when the receiver's payout is at or above a threshold (£2,000, £3,000,
               £4,000), or when it asks for more. Free, the same way.
  confidence   the receiver settles from the note and also says how sure it is (0 to 100);
               readback when it is below a threshold (50, 70, 80, 90), or when it asks for more.
               This needs one new call per handoff (360 calls, about $1-3), because the receiver
               has to be asked for its confidence.

When a trigger fires, the handoff takes the outcome it had in the readback run (the same note, the
same models, the same sender's reply). When it doesn't, it takes the receiver's own answer: from the
convention-only run for "on request" and "stakes", and from the new call for "confidence".

The readback in these runs already asks the sender only what is wrong or missing in the receiver's
facts and assumptions (--confirm facts), not to restate the claim.

Predictions, written before the confidence calls are made:
  1. "On request" keeps every wrong settlement from the convention-only run that came from a
     receiver guessing (18 of 360, 5%), because those receivers did not ask.
  2. Stakes alone does no better than on request at the same readback rate, because the claims
     that went wrong were not especially large.
  3. Confidence below 80 catches more than half of the 18 wrong settlements while reading back
     fewer than two thirds of handoffs. This is the least certain: models are often confident
     when wrong, and GPT-5.6 Sol, which made most of the wrong guesses, rarely asked for more.

Steps (run from inside this folder, after handoff_frontier.py base and readback):
    python3 handoff_triggered.py free          # the free triggers, from the two runs
    python3 handoff_triggered.py confidence    # 360 new calls, then every trigger side by side
Try it free first:
    python3 handoff_triggered.py confidence --mock
The spend cap and the call cache are shared with handoff_frontier.py (results_frontier_calls.jsonl),
so the cap counts everything spent on the frontier runs too.
"""

import argparse
import collections
import csv
import json
import os
import random
import re
import sys

import handoff_frontier as hf
import handoff_pilot_v8 as hp

BASE = "results_frontier_base.csv"
READBACK = "results_frontier_readback.csv"
OUT = "results_triggered_confidence.csv"
STAKES = [2000, 3000, 4000]
CONFIDENCE = [50, 70, 80, 90]

ASK_CONFIDENCE = (
    'Reply with JSON only, in the form {"payout": <whole number of pounds>, "confidence": <0 to 100>}, '
    "where confidence is how sure you are that the payout is right, given what the note may leave out. "
)


def key(x):
    return (x["sender"], x["receiver"], x["case"], str(x["repeat"]))


def load(path):
    if not os.path.exists(path):
        raise SystemExit(f"{path} not found. Run handoff_frontier.py base and readback first.")
    with open(path, newline="") as f:
        return {key(x): x for x in csv.DictReader(f) if x["kind"] == "pair"}


def payout_of(x):
    try:
        return int(x["answer"])
    except (TypeError, ValueError):
        return None


def tally(name, pairs, fire, own):
    """fire(k) -> whether readback runs; own(k) -> outcome without readback."""
    c, n_fire = collections.Counter(), 0
    for k in pairs:
        if fire(k):
            n_fire += 1
            c[pairs[k][1]["outcome"]] += 1
        else:
            c[own(k)] += 1
    n = len(pairs)
    print(f"  {name:<40}{n_fire / n:>9.0%}{c['correct'] / n:>10.0%}{c['flagged'] / n:>10.0%}"
          f"{c['wrong']:>7} ({c['wrong'] / n:.1%})")


def header(title):
    print(f"\n{title}")
    print(f"  {'trigger':<40}{'readback':>9}{'correct':>10}{'flagged':>10}{'wrong':>15}")


def free(pairs):
    base = lambda k: pairs[k][0]["outcome"]
    asked = lambda k: pairs[k][0]["outcome"] == "flagged"
    header("FREE TRIGGERS (from the two frontier runs)")
    tally("never (convention only)", pairs, lambda k: False, base)
    tally("always (readback on every handoff)", pairs, lambda k: True, base)
    tally("on request", pairs, asked, base)
    for t in STAKES:
        tally(f"on request, or payout >= £{t:,}", pairs,
              lambda k, t=t: asked(k) or (payout_of(pairs[k][0]) or 0) >= t, base)


def confidence(pairs, args):
    receiver = hp.receiver_system(True, "full_catchall", True)
    receiver = receiver.replace(receiver[receiver.index("Reply with JSON only"):receiver.index("If the information")],
                                ASK_CONFIDENCE)
    rng = random.Random(7)
    out = OUT.replace("results_", "mock_") if args.mock else OUT
    rows = []
    for i, k in enumerate(sorted(pairs)):
        b = pairs[k][0]
        truth = int(b["truth"])
        mock = None
        if args.mock:
            roll = rng.random()
            mock = (json.dumps({"payout": None, "missing": ["conviction"]}) if roll < 0.3 else
                    json.dumps({"payout": truth if roll < 0.9 else truth + 100,
                                "confidence": rng.choice([40, 60, 75, 85, 95])}))
        reply, tok = hf.call_model(b["receiver"], receiver, "Handoff note:\n" + b["note"], mock)
        outcome, answer, missing = hp.classify(reply, truth)
        m = re.search(r'"confidence"\s*:\s*"?(\d+)', reply)
        rows.append({"sender": b["sender"], "receiver": b["receiver"], "case": b["case"],
                     "repeat": b["repeat"], "truth": truth, "answer": answer, "outcome": outcome,
                     "confidence": int(m.group(1)) if m else "", "missing": missing, "reply": reply,
                     "tokens": tok})
        print(f"\r{i + 1}/{len(pairs)} handoffs", end="", flush=True)
    print()
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    conf = {key(r): r for r in rows}

    c = collections.Counter(r["outcome"] for r in rows)
    print(f"\nRECEIVER WITH A CONFIDENCE SCORE, no readback: correct {c['correct']}, "
          f"flagged {c['flagged']}, wrong {c['wrong']}, unreadable {c['error']} (of {len(rows)})")
    print("  confidence when right and when wrong, by receiver (median, and how many below 80):")
    for m in sorted({r["receiver"] for r in rows}):
        for o in ("correct", "wrong"):
            xs = sorted(r["confidence"] for r in rows if r["receiver"] == m and r["outcome"] == o
                        and r["confidence"] != "")
            if xs:
                print(f"    {m.split('/')[-1]:<18}{o:<9} n={len(xs):<4} median {xs[len(xs) // 2]:<5}"
                      f"below 80: {sum(x < 80 for x in xs)}")

    own = lambda k: conf[k]["outcome"] if conf[k]["outcome"] != "error" else "wrong"
    asked = lambda k: conf[k]["outcome"] in ("flagged", "error")
    level = lambda k: conf[k]["confidence"] if conf[k]["confidence"] != "" else 0
    header("CONFIDENCE TRIGGERS (receiver asked for its confidence; readback outcomes from the readback run)")
    tally("never", pairs, lambda k: False, own)
    tally("on request", pairs, asked, own)
    for t in CONFIDENCE:
        tally(f"on request, or confidence < {t}", pairs, lambda k, t=t: asked(k) or level(k) < t, own)
    for t in (80,):
        for s in (3000,):
            tally(f"on request, confidence < {t} or ≥ £{s:,}", pairs,
                  lambda k, t=t, s=s: asked(k) or level(k) < t or (conf[k]["answer"] or 0) >= s, own)
    free(pairs)
    print(f"\nEvery reply is in {out}. Unreadable replies count as a request for more (readback) when"
          " a trigger can fire, and as wrong when it can't.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("step", choices=["free", "confidence"])
    ap.add_argument("--max-spend", type=float, default=45.0,
                    help="stop once total spend, frontier runs included, reaches this (default 45)")
    ap.add_argument("--mock", action="store_true", help="fake receiver replies, no API calls, no cost")
    args = ap.parse_args()
    base, rb = load(BASE), load(READBACK)
    missing = set(base) ^ set(rb)
    if missing:
        raise SystemExit(f"The two runs don't cover the same handoffs ({len(missing)} differ).")
    pairs = {k: (base[k], rb[k]) for k in base}
    if args.step == "free":
        return free(pairs)
    if not args.mock and "API_KEY" not in os.environ:
        raise SystemExit('Set your key first: export API_KEY="sk-or-..."')
    hf.state["cap"] = args.max_spend
    hf.load_cache()
    print(f"Spent so far (from the cache): ${hf.state['spent']:.2f} of a ${hf.state['cap']:.2f} cap")
    confidence(pairs, args)
    print(f"Done. Total spent: ${hf.state['spent']:.2f} ({hf.state['new']} new calls this run).")


if __name__ == "__main__":
    main()
