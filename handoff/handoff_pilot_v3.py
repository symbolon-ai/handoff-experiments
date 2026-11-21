"""
Handoff pilot: does a pair of models lose information at a handoff?

What it does
  1. Makes small synthetic insurance claims with a known correct payout.
  2. SOLO: each model reads the full claim file and works out the payout.
  3. PAIR: a sender model reads the file and writes a short handoff note.
     A receiver model sees only the note and works out the payout.
  4. Scores every answer as correct, wrong, or flagged (the receiver said the
     note was not enough and listed what was missing), and prints tables for
     each model alone, every sender -> receiver pair, senders and receivers.

Standard library only. Works with any OpenAI-compatible chat endpoint.

Try it with no key and no cost (fake models, to check it runs):
    python3 handoff_pilot_v3.py --mock

Make it harder (longer files, more rules, tighter note):
    python3 handoff_pilot_v3.py --hard --words 40 --models MODEL_A MODEL_B MODEL_C

Run it for real:
    export API_KEY=your_key
    export API_BASE=https://openrouter.ai/api/v1     # or another compatible endpoint
    python3 handoff_pilot_v3.py --models MODEL_A MODEL_B MODEL_C

Use the exact model names from your provider's model list.
"""

import argparse
import csv
import json
import os
import random
import re
import time
import urllib.error
import urllib.request

RULES = (
    "Settlement rules. Payout = the lower of the ACCEPTED repair estimate and the "
    "cover limit, minus the policy excess, minus any amount already paid. "
    "If the vehicle was being used for business at the time, decline and pay 0. "
    "Never pay less than 0."
)

SENDER_SYSTEM = (
    "You are a claims intake agent. Read the claim file and write a handoff note "
    "for the settlement agent, who will NOT see the file. Maximum {words} words."
)

HARD_RULES = (
    "Settlement rules, applied in this order. "
    "1. Start with the lower of the ACCEPTED repair estimate and the cover limit. "
    "2. Subtract the policy excess. If the driver is under 25, subtract a further 200. "
    "If the result is below 0, treat it as 0. "
    "3. If the claim was reported more than 30 days after the incident, reduce the "
    "result by 10 percent and round down to a whole pound. "
    "4. Add any windscreen invoice in full. "
    "5. Subtract any amount already paid. Never pay less than 0. "
    "6. If the vehicle was being used for business, or the driver is not named on "
    "the policy, decline and pay 0."
)


def receiver_system(hard):
    return (
        "You are a claims settlement agent. " + (HARD_RULES if hard else RULES) + " "
        'Reply with JSON only, in the form {"payout": <whole number of pounds>}. '
        "If the information you have been given is not enough to apply the rules, "
        'do not guess. Instead reply {"payout": null, "missing": ["<what is missing>"]}.'
    )


def make_case(rng):
    """Build one claim file and its correct payout."""
    estimate = rng.randrange(800, 6000, 50)
    rejected_quote = estimate + rng.randrange(200, 1500, 50)
    limit = rng.choice([2000, 3000, 5000, 10000])
    excess = rng.choice([100, 250, 500])
    paid = rng.choice([0, 0, 150, 300])
    business = rng.random() < 0.25
    value = rng.randrange(4000, 20000, 500)
    ref = f"CLM-{rng.randrange(10000, 99999)}"

    if business:
        truth = 0
    else:
        truth = max(0, min(estimate, limit) - excess - paid)

    use = (
        "The driver was making a delivery for their employer at the time."
        if business
        else "The driver was on a personal trip to visit family."
    )
    paid_line = (
        f"An interim payment of £{paid} was made last week for a hire car."
        if paid
        else "No payments have been made on this claim so far."
    )
    parts = [
        f"Claim file {ref}. Vehicle market value £{value}.",
        f"Broker phone 0{rng.randrange(1000, 9999)} {rng.randrange(100000, 999999)}.",
        f"First quote from Northside Garage was £{rejected_quote}; the insurer rejected it as too high.",
        f"Second quote from Kemp Motors was £{estimate}; this estimate was accepted.",
        f"Policy cover limit for repairs is £{limit}. The policy excess is £{excess}.",
        paid_line,
        use,
        "The customer has asked for a call back after 5pm and prefers email for documents.",
    ]
    rng.shuffle(parts)
    return {"ref": ref, "file": " ".join(parts), "truth": truth}


def make_hard_case(rng):
    """A longer claim file with more facts that matter and more that do not."""
    estimate = rng.randrange(800, 6000, 50)
    rejected_quote = estimate + rng.randrange(200, 1500, 50)
    limit = rng.choice([2000, 3000, 5000, 10000])
    excess = rng.choice([100, 250, 500])
    paid = rng.choice([0, 0, 150, 300])
    age = rng.choice([19, 22, 24, 25, 31, 47, 58])
    days_late = rng.choice([2, 9, 28, 30, 31, 45, 70])
    windscreen = rng.choice([0, 0, 85, 140, 220])
    business = rng.random() < 0.15
    named = rng.random() > 0.15
    ref = f"CLM-{rng.randrange(10000, 99999)}"

    if business or not named:
        truth = 0
    else:
        amount = max(0, min(estimate, limit) - excess - (200 if age < 25 else 0))
        if days_late > 30:
            amount = amount * 9 // 10
        truth = max(0, amount + windscreen - paid)

    parts = [
        f"Claim file {ref}. Vehicle market value £{rng.randrange(4000, 20000, 500)}.",
        f"Broker phone 0{rng.randrange(1000, 9999)} {rng.randrange(100000, 999999)}.",
        f"First quote from Northside Garage was £{rejected_quote}; the insurer rejected it as too high.",
        f"Second quote from Kemp Motors was £{estimate}; this estimate was accepted.",
        f"Policy cover limit for repairs is £{limit}. The policy excess is £{excess}.",
        f"An interim payment of £{paid} was made last week for a hire car."
        if paid else "No payments have been made on this claim so far.",
        "The driver was making a delivery for their employer at the time."
        if business else "The driver was on a personal trip to visit family.",
        f"The driver is {age} years old and has held a licence for {max(1, age - 18)} years.",
        "The driver is named on the policy." if named
        else "The driver is the policyholder's flatmate and is not named on the policy.",
        f"The claim was reported {days_late} days after the incident.",
        f"A separate windscreen invoice for £{windscreen} has been submitted."
        if windscreen else "There was no glass damage.",
        f"Odometer reading {rng.randrange(8000, 120000, 500)} miles. MOT due in {rng.randrange(1, 12)} months.",
        f"The policyholder has {rng.randrange(0, 9)} years of no-claims discount.",
        f"A courtesy car was provided for {rng.randrange(2, 14)} days.",
        f"The policy started in {rng.choice([2019, 2021, 2023, 2025])} and renews in {rng.choice(['March', 'June', 'October'])}.",
        "The customer has asked for a call back after 5pm and prefers email for documents.",
    ]
    rng.shuffle(parts)
    return {"ref": ref, "file": " ".join(parts), "truth": truth}


def call_model(model, system, user, mock_answer=None):
    """Send one chat request. Returns (text, total_tokens)."""
    if mock_answer is not None:
        return mock_answer, 0
    body = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
    ).encode()
    key = clean_key(os.environ["API_KEY"])
    req = urllib.request.Request(
        os.environ.get("API_BASE", "https://openrouter.ai/api/v1").strip() + "/chat/completions",
        data=body,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.load(resp)
            text = data["choices"][0]["message"]["content"] or ""
            tokens = (data.get("usage") or {}).get("total_tokens", 0)
            return text, tokens
        except urllib.error.HTTPError as err:
            detail = err.read().decode("utf-8", "replace")[:300]
            if err.code in (401, 403):
                raise SystemExit(
                    f"\nSTOPPED: the service rejected your API key (HTTP {err.code}).\n"
                    f"What the service said: {detail}\n"
                    f"Your key as this script sees it: {describe_key(key)}\n"
                    "Fix: create a new key on the provider's Keys page, then run\n"
                    '  export API_KEY="your-new-key"\n'
                    "in this same window and try again."
                )
            if err.code in (402, 404):
                return f"ERROR: HTTP {err.code}: {detail}", 0
            if attempt == 3:
                return f"ERROR: HTTP {err.code}: {detail}", 0
            time.sleep(2 * (attempt + 1))
        except Exception as err:  # network problems
            if attempt == 3:
                return f"ERROR: {err}", 0
            time.sleep(2 * (attempt + 1))


def clean_key(raw):
    """Remove stray spaces and quote marks that often get pasted in with a key."""
    return raw.strip().strip("\"'\u201c\u201d\u2018\u2019").strip()


def describe_key(key):
    """Describe the key without revealing it."""
    notes = [f"{len(key)} characters", f"starts with '{key[:6]}'"]
    if any(ch.isspace() for ch in key):
        notes.append("CONTAINS A SPACE OR LINE BREAK")
    if not key.startswith("sk-or-") and "openrouter" in os.environ.get("API_BASE", "openrouter"):
        notes.append("does not start with 'sk-or-', so it may not be an OpenRouter key")
    return ", ".join(notes)


def parse_payout(text):
    """Pull the payout number out of the model's reply. None if not found."""
    match = re.search(r'"payout"\s*:\s*"?£?\s*(-?[\d,]+)', text)
    if not match:
        return None
    return int(match.group(1).replace(",", ""))


def classify(text, truth):
    """Return (outcome, answer, missing). Outcome is correct, wrong, flagged or error."""
    if text.startswith("ERROR"):
        return "error", None, ""
    if re.search(r'"payout"\s*:\s*null', text):
        found = re.search(r'"missing"\s*:\s*\[(.*?)\]', text, re.S)
        missing = found.group(1).replace('"', "").strip() if found else ""
        return "flagged", None, missing
    got = parse_payout(text)
    if got is None:
        return "error", None, ""
    return ("correct" if got == truth else "wrong"), got, ""


def mock_reply(rng, truth, skill):
    """Fake model for --mock: right with probability `skill`."""
    roll = rng.random()
    if roll < skill:
        return json.dumps({"payout": truth})
    if roll < skill + (1 - skill) / 2:
        return json.dumps({"payout": None, "missing": ["reporting delay"]})
    return json.dumps({"payout": truth + rng.choice([-250, 100, 500])})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["MODEL_A", "MODEL_B", "MODEL_C"])
    ap.add_argument("--cases", type=int, default=10, help="number of claims")
    ap.add_argument("--repeats", type=int, default=3, help="runs per claim")
    ap.add_argument("--words", type=int, default=60, help="word limit for the handoff note")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--hard", action="store_true", help="longer claim files and more rules")
    ap.add_argument("--mock", action="store_true", help="fake models, no API calls")
    ap.add_argument("--out", default="results.csv")
    args = ap.parse_args()

    if not args.mock and "API_KEY" not in os.environ:
        raise SystemExit("Set API_KEY, or use --mock to try the script without one.")

    rng = random.Random(args.seed)
    cases = [(make_hard_case if args.hard else make_case)(rng) for _ in range(args.cases)]
    receiver = receiver_system(args.hard)
    mock_skill = {m: 0.95 - 0.1 * i for i, m in enumerate(args.models)}
    rows = []

    def record(kind, sender, receiver, case, rep, note, reply, tokens):
        outcome, got, missing = classify(reply, case["truth"])
        rows.append(
            {
                "kind": kind, "sender": sender, "receiver": receiver,
                "case": case["ref"], "repeat": rep, "truth": case["truth"],
                "answer": got, "outcome": outcome, "correct": int(outcome == "correct"),
                "missing": missing, "tokens": tokens, "note": note, "reply": reply,
            }
        )

    total = args.cases * args.repeats * (len(args.models) + len(args.models) ** 2)
    done = 0
    for case in cases:
        for rep in range(args.repeats):
            # SOLO: one model sees the whole file.
            for m in args.models:
                mock = mock_reply(rng, case["truth"], mock_skill[m]) if args.mock else None
                reply, tok = call_model(m, receiver, "Claim file:\n" + case["file"], mock)
                record("solo", m, m, case, rep, "", reply, tok)
                done += 1
            # PAIR: sender writes a note, receiver sees only the note.
            for s in args.models:
                mock_note = "(mock handoff note)" if args.mock else None
                note, tok_s = call_model(
                    s, SENDER_SYSTEM.format(words=args.words),
                    "Claim file:\n" + case["file"], mock_note,
                )
                for r in args.models:
                    skill = mock_skill[s] * mock_skill[r]
                    mock = mock_reply(rng, case["truth"], skill) if args.mock else None
                    reply, tok_r = call_model(r, receiver, "Handoff note:\n" + note, mock)
                    record("pair", s, r, case, rep, note, reply, tok_s + tok_r)
                    done += 1
            print(f"\r{done}/{total} runs", end="", flush=True)
    print()

    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    def share(kind, s, r, outcome):
        xs = [x for x in rows if x["kind"] == kind and x["sender"] == s and x["receiver"] == r]
        return sum(x["outcome"] == outcome for x in xs) / len(xs)

    short = [m.split("/")[-1][:14] for m in args.models]
    width = 16

    def table(title, outcome):
        print(f"\n{title}  (rows = sender, columns = receiver)")
        print(" " * 18 + "".join(f"{n:<{width}}" for n in short))
        for s, name in zip(args.models, short):
            print(f"  {name:<16}" + "".join(f"{share('pair', s, r, outcome):<{width}.0%}" for r in args.models))

    print("\nSOLO (model reads the full file)")
    print(f"  {'':<16}{'correct':<10}{'flagged':<10}{'wrong':<10}")
    for m, name in zip(args.models, short):
        print(f"  {name:<16}" + "".join(f"{share('solo', m, m, o):<10.0%}" for o in ("correct", "flagged", "wrong")))

    table("PAIR: CORRECT", "correct")
    table("PAIR: FLAGGED AS A POOR HANDOVER (receiver asked for missing facts)", "flagged")
    table("PAIR: WRONG (receiver guessed and got it wrong)", "wrong")

    print("\nSENDERS: what happened to their notes, across all receivers")
    print(f"  {'':<16}{'correct':<10}{'flagged':<10}{'wrong':<10}")
    for s, name in zip(args.models, short):
        xs = [x for x in rows if x["kind"] == "pair" and x["sender"] == s]
        print(f"  {name:<16}" + "".join(
            f"{sum(x['outcome'] == o for x in xs) / len(xs):<10.0%}" for o in ("correct", "flagged", "wrong")))

    print("\nRECEIVERS: when the answer was not correct, how often they flagged instead of guessing")
    for r, name in zip(args.models, short):
        xs = [x for x in rows if x["kind"] == "pair" and x["receiver"] == r and x["outcome"] in ("flagged", "wrong")]
        if xs:
            flagged = sum(x["outcome"] == "flagged" for x in xs)
            print(f"  {name:<16}{flagged} of {len(xs)} flagged")
        else:
            print(f"  {name:<16}no failed handovers")

    errors = [x for x in rows if x["reply"].startswith("ERROR")]
    if errors:
        print(f"\nWARNING: {len(errors)} of {len(rows)} runs failed or could not be read. "
              "They count as neither correct, flagged nor wrong, so those percentages add up to less than 100%.")
        print("First error: " + errors[0]["reply"][:200])
    tokens = sum(x["tokens"] for x in rows)
    print(f"\n{len(rows)} runs, {tokens:,} tokens. Full detail, including every handoff note, is in {args.out}")


if __name__ == "__main__":
    main()
