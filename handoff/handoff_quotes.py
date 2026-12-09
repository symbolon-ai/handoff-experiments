"""
Second domain: does experiment 3's result hold outside insurance claims?

Experiment 3 (handoff_pilot_v5.py) found that handoffs between models failed on what went unsaid,
and that a shared convention (anything not mentioned is normal) plus three facts that must always
be stated took handoffs from about 30% correct to 100%, and to 98% with notes cut to 12 words.
Every experiment so far used motor-insurance claims. This script reruns experiment 3 unchanged,
with the same three models, on a different task: approving payment of a supplier's invoice.

The task keeps the structure of the hard claim task, rule for rule, so that only the domain and
the wording change:

  claims (experiment 3)                       invoices (this script)
  accepted repair estimate (one rejected)     accepted supplier quote (one rejected)
  cover limit                                 purchase-order limit
  policy excess                               agreed volume discount
  driver under 25: subtract a further 200     goods arrived damaged: subtract a further 200
  reported more than 30 days late: -10%       invoiced more than 30 days after delivery: -10%
  windscreen invoice: add in full             separate delivery charge: add in full
  interim payment: subtract                   deposit already paid: subtract
  business use, or driver not named: pay 0    personal purchase, or supplier not approved: pay 0

Because the structure is the same, this tests whether the result depends on the insurance
setting and its wording, not whether it holds for a differently shaped task.

Predictions, written before the run:
  1. With no convention, handoffs fail far more often than solo work, as in experiment 1
     (about 30% of handoffs right there; we expect under 60% here).
  2. With the convention and required facts at 40 words, at least 95% of handoffs are right
     (100% in experiment 3).
  3. At 12 words, at least 90% are right (98% in experiment 3).

Steps (run from inside this folder):
    python3 handoff_quotes.py --check           # are the three models still listed? (free)
    python3 handoff_quotes.py none --mock       # free dry run
    python3 handoff_quotes.py none              # no convention, 40-word notes
    python3 handoff_quotes.py full              # convention plus required facts, 40 words
    python3 handoff_quotes.py full12            # the same, 12-word notes
Each step is about 450 calls to small models: well under $1 each. Replies are saved to
results_quotes_calls.jsonl; a step that stops can be run again at no cost for calls already made.
"""

import argparse
import os
import sys

import handoff_frontier as hf
import handoff_pilot_v5 as hp

MODELS = ["anthropic/claude-haiku-5.5", "google/gemini-3.8-flash", "openai/gpt-5-mini"]
COMMON = ["--hard", "--cases", "10", "--repeats", "3"]
STEPS = {
    "none": COMMON + ["--words", "40", "--seed", "1", "--convention", "none", "--out", "results_quotes_none.csv"],
    "full": COMMON + ["--words", "40", "--seed", "1", "--convention", "full", "--out", "results_quotes_full.csv"],
    "full12": COMMON + ["--words", "12", "--seed", "2", "--convention", "full",
                        "--out", "results_quotes_full_w12.csv"],
}

SENDER_SYSTEM = (
    "You are an accounts-payable intake agent. Read the purchase file and write a handoff note "
    "for the payment approval agent, who will NOT see the file. Maximum {words} words."
)

RULES = (
    "Payment rules, applied in this order. "
    "1. Start with the lower of the ACCEPTED supplier quote and the purchase-order limit. "
    "2. Subtract the agreed volume discount. If the goods arrived damaged, subtract a further 200. "
    "If the result is below 0, treat it as 0. "
    "3. If the supplier invoiced more than 30 days after delivery, reduce the result by 10 percent "
    "and round down to a whole pound. "
    "4. Add any separate delivery charge in full. "
    "5. Subtract any deposit already paid. Never pay less than 0. "
    "6. If the purchase was for personal use, or the supplier is not on the approved supplier list, "
    "decline and pay 0."
)

CONVENTION = (
    "Shared convention for handoff notes: anything not mentioned is assumed to be normal. "
    "Normal means: the purchase was for business use; the supplier is on the approved supplier list; "
    "the goods arrived undamaged; the supplier invoiced within 30 days of delivery; "
    "there is no separate delivery charge; and no deposit has been paid. "
    "Only facts that differ from normal need to be stated."
)

REQUIRED = (
    "Whatever else is left out, always state the accepted supplier quote, "
    "the purchase-order limit and the agreed volume discount."
)


def receiver_system(hard, convention="none"):
    shared = ""
    if convention in ("receiver", "both", "full"):
        shared = hp.shared_text(convention) + " Apply this convention when reading a handoff note. "
    return (
        "You are a payment approval agent. " + RULES + " " + shared +
        'Reply with JSON only, in the form {"payout": <whole number of pounds to pay>}. '
        "If the information you have been given is not enough to apply the rules, "
        'do not guess. Instead reply {"payout": null, "missing": ["<what is missing>"]}.'
    )


def make_hard_case(rng):
    """One purchase file and the correct payment, built like make_hard_case in handoff_pilot_v5."""
    quote = rng.randrange(800, 6000, 50)
    rejected = quote + rng.randrange(200, 1500, 50)
    limit = rng.choice([2000, 3000, 5000, 10000])
    discount = rng.choice([100, 250, 500])
    deposit = rng.choice([0, 0, 150, 300])
    damaged = rng.random() < 3 / 7
    days_late = rng.choice([2, 9, 28, 30, 31, 45, 70])
    delivery = rng.choice([0, 0, 85, 140, 220])
    personal = rng.random() < 0.15
    approved = rng.random() > 0.15
    ref = f"PO-{rng.randrange(10000, 99999)}"

    if personal or not approved:
        truth = 0
    else:
        amount = max(0, min(quote, limit) - discount - (200 if damaged else 0))
        if days_late > 30:
            amount = amount * 9 // 10
        truth = max(0, amount + delivery - deposit)

    item = rng.choice(["office chairs", "laptop docks", "standing desks", "label printers"])
    parts = [
        f"Purchase file {ref} for {rng.randrange(4, 40)} {item}. List value £{rng.randrange(4000, 20000, 500)}.",
        f"Supplier contact 0{rng.randrange(1000, 9999)} {rng.randrange(100000, 999999)}.",
        f"The first quote, from Northgate Supplies, was £{rejected}; procurement rejected it as too high.",
        f"The second quote, from Kemp Trade, was £{quote}; this quote was accepted.",
        f"The purchase-order limit is £{limit}. The agreed volume discount is £{discount}.",
        f"A deposit of £{deposit} was paid to the supplier last week."
        if deposit else "No deposit has been paid on this order.",
        "The items were bought for a manager's personal use at home."
        if personal else "The items are for the new team office.",
        "Some of the goods arrived damaged and were kept at a reduced value."
        if damaged else "The goods arrived in good condition.",
        "Kemp Trade is on the approved supplier list." if approved
        else "Kemp Trade is not yet on the approved supplier list; its application is pending.",
        f"The supplier invoiced {days_late} days after delivery.",
        f"A separate delivery charge of £{delivery} has been invoiced."
        if delivery else "Delivery was included in the quote.",
        f"Delivery took {rng.randrange(2, 15)} working days. Warranty runs for {rng.randrange(1, 6)} years.",
        f"The supplier has been used {rng.randrange(0, 9)} times before.",
        f"The goods were checked in by the facilities team on day {rng.randrange(1, 5)} after arrival.",
        f"The budget holder's cost centre is CC-{rng.randrange(100, 999)}, renewed each {rng.choice(['April', 'July', 'January'])}.",
        "The requester has asked to be copied on the payment confirmation by email.",
    ]
    rng.shuffle(parts)
    return {"ref": ref, "file": " ".join(parts), "truth": truth}


_frontier_call = hf.call_model


def call_model(model, system, user, mock_answer=None):
    user = user.replace("Claim file:\n", "Purchase file:\n", 1)
    return _frontier_call(model, system, user, mock_answer)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("step", nargs="?", choices=sorted(STEPS))
    ap.add_argument("--check", action="store_true", help="check the models are listed; spends nothing")
    ap.add_argument("--max-spend", type=float, default=10.0,
                    help="stop once spend on this experiment reaches this many dollars (default 10)")
    ap.add_argument("--mock", action="store_true", help="fake models, no API calls, no cost")
    args = ap.parse_args()
    hf.MODELS = MODELS
    hf.CACHE = "results_quotes_calls.jsonl"
    if args.check:
        return hf.check()
    if not args.step:
        ap.error("say which step: none, full or full12 (or use --check)")
    if not args.mock and "API_KEY" not in os.environ:
        raise SystemExit('Set your key first, in this Terminal window: export API_KEY="sk-or-..."')
    hf.state["cap"] = args.max_spend
    hf.load_cache()
    print(f"Spent so far on this experiment: ${hf.state['spent']:.2f} of a ${hf.state['cap']:.2f} cap")

    hp.SENDER_SYSTEM, hp.CONVENTION, hp.REQUIRED = SENDER_SYSTEM, CONVENTION, REQUIRED
    hp.receiver_system, hp.make_hard_case, hp.call_model = receiver_system, make_hard_case, call_model

    argv = ["--models"] + MODELS + STEPS[args.step]
    out = argv[argv.index("--out") + 1]
    if args.mock:
        out = out.replace("results_", "mock_")
        argv[argv.index("--out") + 1] = out
        argv += ["--mock"]
    if os.path.exists(out):
        os.replace(out, out + ".previous")   # rebuilt from the cache, as in handoff_frontier.py
    sys.argv = ["handoff_pilot_v5.py"] + argv
    hp.main()
    print(f"Done. Spent on this experiment: ${hf.state['spent']:.2f} ({hf.state['new']} new calls this run).")


if __name__ == "__main__":
    main()
