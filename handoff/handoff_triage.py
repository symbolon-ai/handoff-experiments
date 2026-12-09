"""
A differently shaped task: does the convention, and readback, still work when the rules are not a
chain of sums?

The claims task and the invoice task (handoff_quotes.py) share one shape: start from an amount,
subtract, adjust, add, decline. This task is IT incident triage. The answer is a category, a priority
and a team, and the rules interact: one overrides everything, two bucket and shift a level, one is
an exemption to another, and the route depends on timing, not on the service alone.

Rules (the triage agent's):
  1. Any sign of a security breach: priority P1, route Security, whatever else applies.
  2. Otherwise, impact from users affected: 500 or more high; 50-499 medium; under 50 low.
  3. If the service is Payments (customer-facing), raise impact one level (high stays high).
  4. If a working workaround exists, lower impact one level (low stays low), unless the
     customer is enterprise tier.
  5. Priority: high P1, medium P2, low P3. If fewer than 4 hours of the SLA remain, raise
     priority one level (P1 stays P1).
  6. Route: if the incident began within 2 hours after a deployment, Release; otherwise the team
     that owns the service (Payments, Messaging or Internal Tools).

Convention (anything not mentioned is normal): no sign of a security breach; no workaround;
standard-tier customer; at least 4 hours of the SLA remain; the incident did not begin within 2
hours of a deployment. Required: always state the number of users affected and the service.

Conditions, with the same three small models as experiment 3 (12 incidents, 3 repeats, all nine
sender -> receiver pairs, plus each model solo):
  none      no convention, 40-word notes
  full      convention plus required facts, 40-word notes
  full20    the same, 20-word notes
  readback  full20 plus assumption readback with facts-only confirmation
About 2,900 calls, roughly $2-4.

Predictions, written before the run:
  1. Solo, every model gets at least 90% right (the rules are harder to apply than the claims rules).
  2. With no convention, under half of handoffs are right.
  3. The convention takes handoffs to at least 90% at 40 words.
  4. At 20 words, readback cuts wrong answers by at least half compared with full20 alone.

Steps:
    python3 handoff_triage.py --mock            # free dry run
    caffeinate -i python3 handoff_triage.py     # all four conditions (about 20-40 minutes)
    python3 handoff_triage.py --summary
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
OUT = "results_triage.csv"
CONDITIONS = {"none": ("none", 40, False), "full": ("full", 40, False),
              "full20": ("full", 20, False), "readback": ("full", 20, True)}
TEAMS = {"Payments": "Payments", "Email": "Messaging", "Wiki": "Internal Tools"}

RULES = (
    "Triage rules, applied in this order. "
    "1. If there is any sign of a security breach, the priority is P1 and the route is Security, whatever else applies; stop. "
    "2. Otherwise set impact from the number of users affected: 500 or more is high; 50 to 499 is medium; under 50 is low. "
    "3. If the affected service is Payments, which is customer-facing, raise impact one level (high stays high). "
    "4. If a working workaround exists, lower impact one level (low stays low), unless the customer is enterprise tier. "
    "5. Priority: high impact is P1, medium is P2, low is P3. If fewer than 4 hours of the SLA remain, raise the "
    "priority one level (P1 stays P1). "
    "6. Route: if the incident began within 2 hours after a deployment, route to Release; otherwise route to the team "
    "that owns the service: Payments for Payments, Messaging for Email, Internal Tools for Wiki."
)
CONVENTION = (
    "Shared convention for handoff notes: anything not mentioned is assumed to be normal. Normal means: there is "
    "no sign of a security breach; there is no workaround; the customer is standard tier; at least 4 hours of the "
    "SLA remain; and the incident did not begin within 2 hours of a deployment. Only facts that differ from normal "
    "need to be stated."
)
REQUIRED = "Whatever else is left out, always state the number of users affected and the affected service."


def shared(conv):
    return CONVENTION + " " + REQUIRED if conv == "full" else ""


def sender_system(conv, words):
    return ("You are a service-desk intake agent. Read the incident ticket and write a handoff note for the triage "
            f"agent, who will NOT see the ticket. Maximum {words} words. " + shared(conv)).strip()


def receiver_system(conv):
    s = shared(conv)
    return ("You are an incident triage agent. " + RULES + " " + (s + " Apply this convention when reading a "
            "handoff note. " if s else "") +
            'Reply with JSON only, in the form {"priority": "P1", "route": "<team>"}. If the information you have '
            'been given is not enough to apply the rules, do not guess. Instead reply {"priority": null, '
            '"missing": ["<what is missing>"]}.')


def readback_system(conv):
    return (receiver_system(conv).split("Reply with JSON only")[0] +
            "Before you triage this incident, read back to the sender, in your own words, each fact from the note "
            "that you will rely on, and then, for each triage rule, what you are assuming where the note says "
            "nothing. Reply with the readback only, as a short list.")


CONFIRM = hp.CONFIRM_FACTS.replace("insurance claim", "incident").replace("claim file", "ticket").replace(
    "the claim", "the incident").replace("settlement rules", "triage rules")


def make_case(rng):
    users = rng.choice([12, 25, 35, 80, 150, 220, 640, 1500])
    service = rng.choice(["Payments", "Email", "Wiki"])
    workaround = rng.random() < 0.3
    enterprise = rng.random() < 0.3
    breach = rng.random() < 0.12
    sla = rng.choice([2, 3, 6, 8, 12, 24, 48])
    deploy = rng.random() < 0.25
    ref = f"INC-{rng.randrange(10000, 99999)}"
    if breach:
        truth = ("P1", "Security")
    else:
        level = 2 if users >= 500 else 1 if users >= 50 else 0
        if service == "Payments":
            level = min(2, level + 1)
        if workaround and not enterprise:
            level = max(0, level - 1)
        p = 3 - level
        if sla < 4:
            p = max(1, p - 1)
        truth = (f"P{p}", "Release" if deploy else TEAMS[service])
    svc_text = {"Payments": "the Payments checkout service", "Email": "the Email service",
                "Wiki": "the internal Wiki"}[service]
    parts = [
        f"Ticket {ref}, logged at {rng.randrange(7, 19)}:{rng.choice(['05', '20', '40'])} by {rng.choice(['A. Shah', 'M. Brennan', 'K. Osei'])}.",
        f"About {users} users cannot use {svc_text}.",
        "Users can complete the task by switching to the backup portal, which works." if workaround
        else "No one has found a way around the problem.",
        f"The affected customer is on the {'enterprise' if enterprise else 'standard'} support plan.",
        "Shortly before the failure, the reporter saw logins to admin accounts from an unfamiliar country."
        if breach else "No security alerts have been raised.",
        f"{sla} hours remain before the SLA deadline.",
        f"The problem began {rng.choice([20, 45, 90])} minutes after a deployment to production."
        if deploy else f"The last deployment was {rng.randrange(2, 9)} days ago.",
        f"The reporter is using {rng.choice(['Chrome', 'Firefox', 'Safari', 'Edge'])} in the {rng.choice(['London', 'Leeds', 'Dublin'])} office.",
        f"This customer has raised {rng.randrange(0, 12)} tickets this year.",
        f"Monitoring shows CPU at {rng.randrange(20, 95)}% on the affected hosts.",
        "The reporter asked for updates by email rather than phone.",
    ]
    rng.shuffle(parts)
    return {"ref": ref, "file": " ".join(parts), "truth": truth}


def classify(text, truth):
    if text.startswith("ERROR"):
        return "error", ""
    if re.search(r'"priority"\s*:\s*null', text):
        return "flagged", ""
    p = re.search(r'"priority"\s*:\s*"(P[1-4])"', text)
    r = re.search(r'"route"\s*:\s*"([^"]+)"', text)
    if not p or not r:
        return "error", ""
    got = (p.group(1), r.group(1).strip())
    if got == truth:
        return "correct", f"{got[0]}/{got[1]}"
    part = "both" if got[0] != truth[0] and got[1].lower() != truth[1].lower() else \
        "priority" if got[0] != truth[0] else "route" if got[1].lower() != truth[1].lower() else "none"
    return ("correct" if part == "none" else "wrong"), f"{got[0]}/{got[1]} ({part})"


def mock(rng, truth, skill):
    r = rng.random()
    if r < skill:
        return json.dumps({"priority": truth[0], "route": truth[1]})
    if r < skill + (1 - skill) / 2:
        return json.dumps({"priority": None, "missing": ["workaround"]})
    return json.dumps({"priority": "P3" if truth[0] != "P3" else "P2", "route": truth[1]})


def k(*parts):
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:32]


def job(calls, cond, case, rep, s, r, mrng):
    truth = case["truth"]
    if s is None:   # solo
        reply = calls.ask(k("solo", r, case["ref"], rep), r, receiver_system("none"),
                          "Incident ticket:\n" + case["file"], mock(mrng, truth, 0.95))
        o, a = classify(reply, truth)
        return {"condition": "solo", "sender": r, "receiver": r, "case": case["ref"], "repeat": rep,
                "truth": "/".join(truth), "answer": a, "outcome": o, "note": "", "confirmation": "", "reply": reply}
    conv, words, rb = CONDITIONS[cond]
    sender = sender_system(conv, words)
    note = calls.ask(k("note", s, sender, case["ref"], rep), s, sender, "Incident ticket:\n" + case["file"],
                     "(mock note)")
    receiver = receiver_system(conv)
    user, conf = "Handoff note:\n" + note, ""
    if rb:
        readback = calls.ask(k("readback", r, note, rep), r, readback_system(conv), user, "- (mock readback)")
        conf = calls.ask(k("confirm", s, note, readback, rep), s, CONFIRM,
                         "Incident ticket:\n" + case["file"] + "\n\nYour handoff note:\n" + note
                         + "\n\nThe other agent's readback:\n" + readback, "CONFIRMED")
        user += "\n\nYour readback:\n" + readback + "\n\nThe sender's reply to your readback:\n" + conf
    skill = {"none": 0.4, "full": 0.92, "full20": 0.85, "readback": 0.95}[cond]
    reply = calls.ask(k("triage", r, receiver, user, rep), r, receiver, user, mock(mrng, truth, skill))
    o, a = classify(reply, truth)
    return {"condition": cond, "sender": s, "receiver": r, "case": case["ref"], "repeat": rep,
            "truth": "/".join(truth), "answer": a, "outcome": o, "note": note, "confirmation": conf, "reply": reply}


def summary(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    print(f"\n{'condition':<11}{'n':>5}{'correct':>9}{'asked':>8}{'wrong':>13}   wrong part (priority / route / both)")
    for cond in ["solo"] + list(CONDITIONS):
        xs = [x for x in rows if x["condition"] == cond]
        if not xs:
            continue
        c = collections.Counter(x["outcome"] for x in xs)
        parts = collections.Counter(re.search(r"\((\w+)\)", x["answer"]).group(1)
                                    for x in xs if x["outcome"] == "wrong")
        n = len(xs)
        print(f"{cond:<11}{n:>5}{c['correct'] / n:>9.0%}{c['flagged'] / n:>8.0%}{c['wrong']:>6} ({c['wrong'] / n:>4.1%})"
              f"   {parts['priority']} / {parts['route']} / {parts['both']}")
    print("\nBY RECEIVER (pairs): correct / asked / wrong")
    for cond in CONDITIONS:
        line = []
        for m in MODELS:
            xs = [x for x in rows if x["condition"] == cond and x["receiver"] == m]
            c = collections.Counter(x["outcome"] for x in xs)
            line.append(f"{m.split('/')[-1]} {c['correct']}/{c['flagged']}/{c['wrong']}")
        print(f"  {cond:<10}" + "   ".join(line))
    errs = sum(x["outcome"] == "error" for x in rows)
    if errs:
        print(f"Unreadable replies: {errs}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--cases", type=int, default=12)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--parallel", type=int, default=6)
    ap.add_argument("--max-spend", type=float, default=8.0)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--summary", action="store_true")
    args = ap.parse_args()
    out = OUT.replace("results_", "mock_") if args.mock else OUT
    if args.summary:
        return summary(out)
    calls = Calls("results_triage_calls.jsonl", args.max_spend, args.mock)
    if not args.mock:
        print(f"Spent so far on this experiment: ${calls.spent:.2f} of a ${args.max_spend:.2f} cap")
    rng = random.Random(11)   # seed chosen (before any run) so the 12 incidents cover every rule and route
    cases = [make_case(rng) for _ in range(args.cases)]
    jobs = [("solo", c, rep, None, m) for c in cases for rep in range(args.repeats) for m in MODELS]
    jobs += [(cond, c, rep, s, r) for cond in CONDITIONS for c in cases for rep in range(args.repeats)
             for s in MODELS for r in MODELS]
    rows = []
    with ThreadPoolExecutor(args.parallel) as pool:
        futs = [pool.submit(job, calls, *j, random.Random(f"{j[0]}{j[1]['ref']}{j[2]}{j[3]}{j[4]}")) for j in jobs]
        for i, fut in enumerate(as_completed(futs), 1):
            rows.append(fut.result())
            if i % 25 == 0 or i == len(futs):
                spent = f", ${calls.spent:.2f} spent" if not args.mock else ""
                print(f"\r{i}/{len(futs)} handoffs{spent}", end="", flush=True)
    print()
    rows.sort(key=lambda x: (x["condition"], x["case"], x["repeat"], x["sender"], x["receiver"]))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    summary(out)
    print(f"\nEvery handoff is in {out}.")
    if not args.mock:
        print(calls.report())


if __name__ == "__main__":
    main()
