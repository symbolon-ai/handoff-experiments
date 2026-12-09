"""
Longer chains: do omissions compound when a claim passes through several agents, and where should
the readback go?

Every earlier experiment had one handoff: intake agent -> settler. Real pipelines pass work along
chains. Here a claim goes from an intake agent (who reads the file) through zero, one or two relay
agents (who see only the note they were given and write a new one) to a settler. Notes are capped
at 20 words throughout, with the convention (anything not mentioned is normal, plus the facts that
must always be stated, plus "state anything else unusual").

Chains: 1 handoff (intake > settler), 2 (intake > relay > settler), 3 (intake > relay > relay > settler).
Conditions:
  none     no readback
  hop      at every handoff the receiver reads back its facts and assumptions to the agent that
           sent it, who checks them against what that agent itself was given
  source   only the settler reads back, and to the intake agent, who has the claim file
(With one handoff, hop and source are the same, so it is run once, as "readback".)

Task and models: the hard claims with surprises from the readback experiment (seed 5, 20 claims,
2 repeats) and the same three small models: Claude Haiku 5.5, Gemini 3.8 Flash and GPT-5 mini.
Each chain uses the three models in turn, starting from each in rotation, so every chain mixes labs.
About 4,900 calls, roughly $3-6.

Predictions, written before the run:
  1. Without readback, wrong settlements rise with chain length: from about 11% at one handoff
     (as in the readback experiment) to over 15% at three.
  2. Readback at every hop does worse than readback to the source, because a relay cannot correct
     a fact it never received.
  3. Readback to the source keeps wrong settlements under 3% at every length.

Steps (run from inside this folder):
    python3 handoff_chains.py --mock                      # free dry run
    caffeinate -i python3 handoff_chains.py               # the real run (about 30-60 minutes)
    python3 handoff_chains.py --summary                   # reprint the tables
"""

import argparse
import collections
import csv
import hashlib
import json
import random
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

import handoff_pilot_v8 as hp
from handoff_calls import Calls

MODELS = ["anthropic/claude-haiku-5.5", "google/gemini-3.8-flash", "openai/gpt-5-mini"]
WORDS = 20
OUT = "results_chains.csv"
CELLS = [(1, "none"), (1, "readback"), (2, "none"), (2, "hop"), (2, "source"),
         (3, "none"), (3, "hop"), (3, "source")]

SHARED = hp.shared_text("full_catchall")
INTAKE = hp.sender_system(WORDS, "full_catchall")
SETTLER = hp.receiver_system(True, "full_catchall", True)
SETTLER_READBACK = SETTLER.split("Reply with JSON only")[0] + hp.READBACK_ASK["assumptions"]
RELAY = ("You are a claims routing agent. You have not seen the claim file. Pass the claim on to the next "
         f"agent, who will see only your note. Write a handoff note of at most {WORDS} words. " + SHARED)
RELAY_READBACK = ("You are a claims routing agent. You have not seen the claim file. " + SHARED +
                  " Before you pass this claim on, read back to the agent who sent it, in your own words, each "
                  "fact from its note that you will pass on, and then what you are assuming where the note says "
                  "nothing, for each item the convention covers. Reply with the readback only, as a short list.")
CONFIRM_RELAY = (
    "You passed on a handoff note about an insurance claim. You have not seen the claim file: below is what you "
    "were given. The next agent has read back what it understood and what it is assuming where your note says "
    "nothing. Check only its facts and assumptions against what you were given: is any of them wrong, and is any "
    "fact missing that you were given? You do not know the settlement rules, so do not comment on how they are "
    "applied. If nothing is wrong or missing, reply CONFIRMED. Otherwise reply CORRECTIONS: followed by each "
    "correction, briefly.")
CONFIRM_SOURCE = (
    "You wrote the first handoff note about the insurance claim below. It was passed on through other agents to a "
    "settlement agent, which has read back what it understood and what it is assuming where its note says "
    "nothing. Check only the facts and assumptions about the claim against the claim file: is any of them wrong, "
    "and is any fact missing that the claim file contains? You do not know the settlement rules, so do not "
    "comment on how the other agent applies them. If nothing is wrong or missing, reply CONFIRMED. Otherwise "
    "reply CORRECTIONS: followed by each correction, briefly.")

SURPRISE_WORDS = {"modified": re.compile(r"modif|undeclared|alter", re.I),
                  "convicted": re.compile(r"convict|offen|endorse|points|speeding|motoring", re.I)}


def key(*parts):
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:32]


def chain(calls, length, cond, rot, case, rep, mrng):
    agents = [MODELS[(rot + i) % 3] for i in range(length + 1)]
    mock = calls.mock
    ask = lambda role, m, system, user, mt=None: calls.ask(key(role, m, system, user, rep), m, system, user, mt)
    notes = [ask("intake", agents[0], INTAKE, "Claim file:\n" + case["file"], "(mock note)")]
    given = ["Claim file:\n" + case["file"]]       # what each agent had in front of it
    readbacks, replies = [], []
    for i in range(1, length + 1):
        receiver, incoming = agents[i], notes[i - 1]
        settling = i == length
        context = "Handoff note:\n" + incoming
        local = cond in ("hop", "readback")
        to_source = cond == "source" and settling
        if local or to_source:
            rb = ask("readback", receiver, SETTLER_READBACK if settling else RELAY_READBACK, context,
                     "- (mock readback)")
            if to_source or i == 1:
                conf_sys = CONFIRM_SOURCE if (to_source and i > 1) else hp.CONFIRM_FACTS
                label = ("The handoff note the other agent received:\n" if conf_sys == CONFIRM_SOURCE
                         else "Your handoff note:\n")
                conf = ask("confirm", agents[0], conf_sys,
                           "Claim file:\n" + case["file"] + "\n\n" + label + incoming
                           + "\n\nThe other agent's readback:\n" + rb,
                           "CONFIRMED" if mrng.random() < 0.7 else "CORRECTIONS: (mock)")
            else:
                conf = ask("confirm", agents[i - 1], CONFIRM_RELAY,
                           "What you were given:\n" + given[i - 1] + "\n\nYour handoff note:\n" + incoming
                           + "\n\nThe other agent's readback:\n" + rb,
                           "CONFIRMED" if mrng.random() < 0.7 else "CORRECTIONS: (mock)")
            context += "\n\nYour readback:\n" + rb + "\n\nThe sender's reply to your readback:\n" + conf
            readbacks.append(conf)
        if settling:
            skill = 0.85 ** length + (0.1 if (local or to_source) else 0)
            mt = None
            if mock:
                r = mrng.random()
                mt = json.dumps({"payout": case["truth"]} if r < skill else
                                {"payout": None, "missing": ["x"]} if r < skill + 0.05 else
                                {"payout": case["truth"] + 100})
            reply = ask("settle", receiver, SETTLER, context, mt)
            outcome, answer, missing = hp.classify(reply, case["truth"])
        else:
            notes.append(ask("relay", receiver, RELAY, context, "(mock relay note)"))
            given.append(context)
    surprise = case.get("surprise", "")
    kept = {s: int(bool(SURPRISE_WORDS[s].search(notes[-1]))) for s in SURPRISE_WORDS if s in surprise}
    return {"length": length, "condition": cond, "rotation": rot, "case": case["ref"], "repeat": rep,
            "agents": " > ".join(agents), "truth": case["truth"], "answer": answer, "outcome": outcome,
            "missing": missing, "surprise": surprise, "final_note_mentions": json.dumps(kept),
            "notes": json.dumps(notes), "confirmations": json.dumps(readbacks), "reply": reply}


def summary(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    print(f"\n{'handoffs':<10}{'readback':<10}{'correct':>9}{'asked':>9}{'wrong':>14}   unusual facts still in the last note")
    for length, cond in CELLS:
        xs = [x for x in rows if int(x["length"]) == length and x["condition"] == cond]
        if not xs:
            continue
        c = collections.Counter(x["outcome"] for x in xs)
        kept = [v for x in xs for v in json.loads(x["final_note_mentions"]).values()]
        n = len(xs)
        print(f"{length:<10}{cond:<10}{c['correct'] / n:>9.0%}{c['flagged'] / n:>9.0%}"
              f"{c['wrong']:>7} ({c['wrong'] / n:>4.1%})   {sum(kept)}/{len(kept)}")
    errs = sum(x["outcome"] == "error" for x in rows)
    if errs:
        print(f"Unreadable settlements: {errs} (counted in none of the columns)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--cases", type=int, default=20)
    ap.add_argument("--repeats", type=int, default=2)
    ap.add_argument("--parallel", type=int, default=6)
    ap.add_argument("--max-spend", type=float, default=10.0)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--summary", action="store_true")
    args = ap.parse_args()
    out = OUT.replace("results_", "mock_") if args.mock else OUT
    if args.summary:
        return summary(out)
    calls = Calls("results_chains_calls.jsonl", args.max_spend, args.mock)
    if not args.mock:
        print(f"Spent so far on this experiment: ${calls.spent:.2f} of a ${args.max_spend:.2f} cap")
    rng = random.Random(5)
    cases = [hp.make_hard_case(rng, True) for _ in range(args.cases)]
    jobs = [(L, c, rot, case, rep) for (L, c) in CELLS for case in cases
            for rep in range(args.repeats) for rot in range(3)]
    rows = []
    with ThreadPoolExecutor(args.parallel) as pool:
        futs = [pool.submit(chain, calls, *j, random.Random(hash(str(j[:3]) + j[3]["ref"] + str(j[4]))))
                for j in jobs]
        for i, fut in enumerate(as_completed(futs), 1):
            rows.append(fut.result())
            if i % 20 == 0 or i == len(futs):
                spent = f", ${calls.spent:.2f} spent" if not args.mock else ""
                print(f"\r{i}/{len(futs)} chains{spent}", end="", flush=True)
    print()
    rows.sort(key=lambda x: (x["length"], x["condition"], x["case"], x["repeat"], x["rotation"]))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    summary(out)
    print(f"\nEvery chain is in {out}.")
    if not args.mock:
        print(calls.report())


if __name__ == "__main__":
    main()
