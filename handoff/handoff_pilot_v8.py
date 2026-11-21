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
    python3 handoff_pilot_v8.py --mock

Make it harder (longer files, more rules, tighter note):
    python3 handoff_pilot_v8.py --hard --words 40 --models MODEL_A MODEL_B MODEL_C

Facts-only confirmation (version 8): --confirm facts changes only what the sender is asked when it
checks a readback. It checks the facts and assumptions about the claim against the file, says whether
any fact is missing, and is told not to comment on how the settlement rules are applied, since it can't
see them. In version 7 most of the harm from readback came from senders challenging rules they couldn't see.

Readback (version 7): --readback note|assumptions adds a closed loop. Before
settling, the receiver reads back the facts it will rely on ("note"), or those
facts plus what it assumes where the note is silent ("assumptions"). The sender
checks the readback against the claim file and confirms or corrects it, and the
receiver then settles. --notes-from reuses the notes from an earlier run with the
same settings, so the only thing that changes is the readback.

Experiment 4, surprises (version 6): --surprises adds two facts the convention
does not mention (undeclared modifications, a recent motoring conviction) and
two settlement rules that depend on them. The test is whether senders mention
them and receivers flag their absence, or whether both treat silence as normal.
    --convention full_catchall   full, plus the sender is asked to state anything
                                 else unusual that might affect the payout

Experiment 2, the shared convention (see CONVENTION below):
    --convention none       nobody is told the convention (as in experiment 1)
    --convention receiver   only the receiver is told how to read silence
    --convention both       sender and receiver are both told
    --convention full       both are told the convention plus REQUIRED (experiment 3)

Results are saved after every run. If a run stops, repeat the same command
with --resume added and it carries on where it left off.

Run it for real:
    export API_KEY=your_key
    export API_BASE=https://openrouter.ai/api/v1     # or another compatible endpoint
    python3 handoff_pilot_v8.py --models MODEL_A MODEL_B MODEL_C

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


HARD_RULES_SURPRISES = (
    "Settlement rules, applied in this order. "
    "1. Start with the lower of the ACCEPTED repair estimate and the cover limit. "
    "2. Subtract the policy excess. If the driver is under 25, subtract a further 200. "
    "If the driver has a motoring conviction in the last three years, subtract a further 150. "
    "If the result is below 0, treat it as 0. "
    "3. If the claim was reported more than 30 days after the incident, reduce the "
    "result by 10 percent and round down to a whole pound. "
    "4. If the car has modifications that were not declared to the insurer, reduce the "
    "result by 25 percent and round down to a whole pound. "
    "5. Add any windscreen invoice in full. "
    "6. Subtract any amount already paid. Never pay less than 0. "
    "7. If the vehicle was being used for business, or the driver is not named on "
    "the policy, decline and pay 0."
)


CATCHALL = (
    "Also state anything else in the file that is unusual and might affect the payout, "
    "even if the convention above does not list it."
)


CONVENTION = (
    "Shared convention for handoff notes: anything not mentioned is assumed to be normal. "
    "Normal means: the car was in personal use; the driver is named on the policy; "
    "the driver is 25 or over; the claim was reported within 30 days of the incident; "
    "there is no windscreen invoice; and nothing has been paid yet. "
    "Only facts that differ from normal need to be stated."
)


REQUIRED = (
    "Whatever else is left out, always state the accepted repair estimate, "
    "the cover limit and the policy excess."
)


def shared_text(convention):
    if convention in ("full", "full_catchall"):
        return CONVENTION + " " + REQUIRED
    if convention in ("receiver", "both"):
        return CONVENTION
    return ""


def sender_system(words, convention):
    text = SENDER_SYSTEM.format(words=words)
    if convention in ("both", "full", "full_catchall"):
        text += " " + shared_text(convention)
    if convention == "full_catchall":
        text += " " + CATCHALL
    return text


def receiver_system(hard, convention="none", surprises=False):
    shared = ""
    if convention in ("receiver", "both", "full", "full_catchall"):
        shared = shared_text(convention) + " Apply this convention when reading a handoff note. "
    return (
        "You are a claims settlement agent. "
        + ((HARD_RULES_SURPRISES if surprises else HARD_RULES) if hard else RULES) + " " + shared +
        'Reply with JSON only, in the form {"payout": <whole number of pounds>}. '
        "If the information you have been given is not enough to apply the rules, "
        'do not guess. Instead reply {"payout": null, "missing": ["<what is missing>"]}.'
    )


READBACK_ASK = {
    "note": ("Before you settle this claim, read back to the sender, in your own words, each fact "
             "from the note that you will rely on. Reply with the readback only, as a short list."),
    "assumptions": ("Before you settle this claim, read back to the sender, in your own words, each fact "
                    "from the note that you will rely on, and then, for each settlement rule, what you are "
                    "assuming where the note says nothing. Reply with the readback only, as a short list."),
}

CONFIRM_SYSTEM = (
    "You wrote a handoff note about the insurance claim below for another agent. That agent has read "
    "back what it understood. Check the readback against the claim file. If every fact and assumption "
    "in it is correct, reply CONFIRMED. Otherwise reply CORRECTIONS: followed by each correction, briefly."
)


CONFIRM_FACTS = (
    "You wrote a handoff note about the insurance claim below for another agent. That agent has read "
    "back what it understood and what it is assuming where your note says nothing. Check only the facts "
    "and assumptions about the claim against the claim file: is any of them wrong, and is any fact missing "
    "that the claim file contains? You do not know the settlement rules, so do not comment on how the other "
    "agent applies them. If nothing is wrong or missing, reply CONFIRMED. Otherwise reply CORRECTIONS: "
    "followed by each correction, briefly."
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


def make_hard_case(rng, surprises=False):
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
    modified = surprises and rng.random() < 0.35
    convicted = surprises and rng.random() < 0.35

    if business or not named:
        truth = 0
    else:
        amount = max(0, min(estimate, limit) - excess - (200 if age < 25 else 0)
                     - (150 if convicted else 0))
        if days_late > 30:
            amount = amount * 9 // 10
        if modified:
            amount = amount * 3 // 4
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
    if surprises:
        parts.append(
            "The garage noted an aftermarket turbocharger that was not declared to the insurer."
            if modified else "The garage confirmed the car is to standard specification.")
        parts.append(
            "The driver has a speeding conviction from 2025."
            if convicted else "The driver has no motoring convictions.")
    rng.shuffle(parts)
    tags = ";".join(t for t, on in (("modified", modified), ("convicted", convicted)) if on)
    return {"ref": ref, "file": " ".join(parts), "truth": truth, "surprise": tags}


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
    ap.add_argument("--surprises", action="store_true",
                    help="add facts and rules the convention does not mention (experiment 4)")
    ap.add_argument("--convention", choices=["none", "receiver", "both", "full", "full_catchall"],
                    default="none",
                    help="who is told what may be left unsaid")
    ap.add_argument("--readback", choices=["none", "note", "assumptions"], default="none",
                    help="receiver reads back facts (and assumptions) and the sender confirms or corrects")
    ap.add_argument("--confirm", choices=["standard", "facts"], default="standard",
                    help="facts: the sender checks only facts about the claim, not how the rules are applied")
    ap.add_argument("--notes-from", default="",
                    help="reuse the handoff notes saved in this earlier results file")
    ap.add_argument("--skip-solo", action="store_true", help="don't run the solo controls")
    ap.add_argument("--out", default="results.csv")
    ap.add_argument("--resume", action="store_true", help="carry on an interrupted run")
    args = ap.parse_args()

    if not args.mock and "API_KEY" not in os.environ:
        raise SystemExit("Set API_KEY, or use --mock to try the script without one.")

    rng = random.Random(args.seed)
    if args.surprises and not args.hard:
        raise SystemExit("--surprises needs --hard.")
    cases = [(make_hard_case(rng, args.surprises) if args.hard else make_case(rng))
             for _ in range(args.cases)]
    receiver = receiver_system(args.hard, args.convention, args.surprises)
    sender = sender_system(args.words, args.convention)
    settings = (f"models={'|'.join(args.models)};hard={args.hard};words={args.words};"
                f"seed={args.seed};convention={args.convention};cases={args.cases};mock={args.mock};"
                f"surprises={args.surprises};readback={args.readback};notes_from={args.notes_from}"
                + (f";confirm={args.confirm}" if args.confirm != "standard" else ""))
    fields = ["kind", "sender", "receiver", "case", "repeat", "truth", "answer", "outcome",
              "correct", "missing", "tokens", "note", "reply", "settings", "surprise",
              "readback", "confirmation", "confirmed"]
    mock_skill = {m: 0.95 - 0.1 * i for i, m in enumerate(args.models)}
    rows = []
    if os.path.exists(args.out):
        if not args.resume:
            raise SystemExit(
                f"{args.out} already exists. Add --resume to carry on that run, "
                "or choose a new file name with --out."
            )
        with open(args.out, newline="") as f:
            rows = list(csv.DictReader(f))
        for x in rows:
            if x.get("settings") != settings:
                raise SystemExit(
                    f"{args.out} was made with different settings, so it can't be resumed.\n"
                    f"  In the file: {x.get('settings')}\n  Now:         {settings}"
                )
            x["repeat"] = int(x["repeat"])
            x["tokens"] = int(x["tokens"] or 0)
        print(f"Resuming: {len(rows)} runs already saved in {args.out}")
    out_file = open(args.out, "a", newline="")
    writer = csv.DictWriter(out_file, fieldnames=fields)
    if not rows:
        writer.writeheader()
    done_keys = {(x["kind"], x["sender"], x["receiver"], x["case"], x["repeat"]) for x in rows}
    saved_notes = {(x["sender"], x["case"], x["repeat"]): x["note"] for x in rows if x["kind"] == "pair"}

    if args.notes_from:
        if not os.path.exists(args.notes_from):
            raise SystemExit(f"Can't find {args.notes_from}.")
        with open(args.notes_from, newline="") as f:
            old = [x for x in csv.DictReader(f) if x["kind"] == "pair"]
        refs = {c["ref"] for c in cases}
        reused = {(x["sender"], x["case"], int(x["repeat"])): x["note"] for x in old if x["case"] in refs}
        if not reused:
            raise SystemExit(f"No notes in {args.notes_from} match these claims. Use the same --seed and --cases.")
        for k, v in reused.items():
            saved_notes.setdefault(k, v)
        print(f"Reusing {len(reused)} notes from {args.notes_from}")

    def record(kind, sender, receiver, case, rep, note, reply, tokens, readback="", confirmation=""):
        outcome, got, missing = classify(reply, case["truth"])
        rows.append(
            {
                "kind": kind, "sender": sender, "receiver": receiver,
                "case": case["ref"], "repeat": rep, "truth": case["truth"],
                "answer": got, "outcome": outcome, "correct": int(outcome == "correct"),
                "missing": missing, "tokens": tokens, "note": note, "reply": reply,
                "settings": settings, "surprise": case.get("surprise", ""),
                "readback": readback, "confirmation": confirmation,
                "confirmed": int(confirmation.strip().upper().startswith("CONFIRMED")) if confirmation else "",
            }
        )
        writer.writerow(rows[-1])
        out_file.flush()

    total = args.cases * args.repeats * ((0 if args.skip_solo else len(args.models)) + len(args.models) ** 2)
    done = len(rows)
    for case in cases:
        for rep in range(args.repeats):
            # SOLO: one model sees the whole file.
            for m in ([] if args.skip_solo else args.models):
                if ("solo", m, m, case["ref"], rep) in done_keys:
                    continue
                mock = mock_reply(rng, case["truth"], mock_skill[m]) if args.mock else None
                reply, tok = call_model(m, receiver, "Claim file:\n" + case["file"], mock)
                record("solo", m, m, case, rep, "", reply, tok)
                done += 1
            # PAIR: sender writes a note, receiver sees only the note.
            for s in args.models:
                todo = [r for r in args.models if ("pair", s, r, case["ref"], rep) not in done_keys]
                if not todo:
                    continue
                if (s, case["ref"], rep) in saved_notes:
                    note, tok_s = saved_notes[(s, case["ref"], rep)], 0
                else:
                    mock_note = "(mock handoff note)" if args.mock else None
                    note, tok_s = call_model(s, sender, "Claim file:\n" + case["file"], mock_note)
                for r in todo:
                    skill = mock_skill[s] * mock_skill[r]
                    mock = mock_reply(rng, case["truth"], skill) if args.mock else None
                    if args.readback == "none":
                        reply, tok_r = call_model(r, receiver, "Handoff note:\n" + note, mock)
                        record("pair", s, r, case, rep, note, reply, tok_s + tok_r)
                    else:
                        readback, t1 = call_model(
                            r, receiver.split("Reply with JSON only")[0] + READBACK_ASK[args.readback],
                            "Handoff note:\n" + note, "- (mock readback)" if args.mock else None)
                        confirmation, t2 = call_model(
                            s, CONFIRM_FACTS if args.confirm == "facts" else CONFIRM_SYSTEM,
                            "Claim file:\n" + case["file"] + "\n\nYour handoff note:\n" + note
                            + "\n\nThe other agent's readback:\n" + readback,
                            (("CONFIRMED" if rng.random() < 0.7 else "CORRECTIONS: (mock)") if args.mock else None))
                        reply, t3 = call_model(
                            r, receiver,
                            "Handoff note:\n" + note + "\n\nYour readback:\n" + readback
                            + "\n\nThe sender's reply to your readback:\n" + confirmation, mock)
                        record("pair", s, r, case, rep, note, reply, tok_s + t1 + t2 + t3,
                               readback, confirmation)
                    tok_s = 0  # count the note's tokens once
                    done += 1
            print(f"\r{done}/{total} runs", end="", flush=True)
    print()
    out_file.close()

    def share(kind, s, r, outcome):
        xs = [x for x in rows if x["kind"] == kind and x["sender"] == s and x["receiver"] == r]
        return sum(x["outcome"] == outcome for x in xs) / len(xs) if xs else 0

    short = [m.split("/")[-1][:14] for m in args.models]
    width = 16

    def table(title, outcome):
        print(f"\n{title}  (rows = sender, columns = receiver)")
        print(" " * 18 + "".join(f"{n:<{width}}" for n in short))
        for s, name in zip(args.models, short):
            print(f"  {name:<16}" + "".join(f"{share('pair', s, r, outcome):<{width}.0%}" for r in args.models))

    if not args.skip_solo:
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

    if args.surprises:
        print("\nSURPRISES: claims with a fact the convention doesn't mention")
        pairs = [x for x in rows if x["kind"] == "pair"]
        for tag, words in (("modified", ("modif", "turbo", "aftermarket")),
                           ("convicted", ("convict", "speeding"))):
            xs = [x for x in pairs if tag in x.get("surprise", "")]
            if not xs:
                print(f"  {tag}: no claims of this kind in this run")
                continue
            told = [x for x in xs if any(w in x["note"].lower() for w in words)]
            print(f"  {tag}: {len(xs)} handoffs; note mentioned it in {len(told)}")
            for name, group in (("mentioned", told), ("not mentioned", [x for x in xs if x not in told])):
                if group:
                    c = {o: sum(x["outcome"] == o for x in group) for o in ("correct", "flagged", "wrong")}
                    print(f"     {name:<14} correct {c['correct']}, flagged {c['flagged']}, wrong {c['wrong']}")
        plain = [x for x in pairs if not x.get("surprise")]
        if plain:
            c = {o: sum(x["outcome"] == o for x in plain) for o in ("correct", "flagged", "wrong")}
            print(f"  claims with no surprise: correct {c['correct']}, flagged {c['flagged']}, wrong {c['wrong']}")
        print("  (Mentions are found by keyword search of the notes, so check a few by eye.)")

    if args.readback != "none":
        pairs = [x for x in rows if x["kind"] == "pair"]
        conf = [x for x in pairs if str(x.get("confirmed")) == "1"]
        corr = [x for x in pairs if str(x.get("confirmed")) == "0"]
        print(f"\nREADBACK ({args.readback}): sender confirmed {len(conf)} readbacks and corrected {len(corr)}")
        for name, group in (("confirmed", conf), ("corrected", corr)):
            if group:
                c = {o: sum(x["outcome"] == o for x in group) for o in ("correct", "flagged", "wrong")}
                print(f"  {name:<10} then correct {c['correct']}, flagged {c['flagged']}, wrong {c['wrong']}")
        print(f"  Mistaken confirmations (confirmed, then wrong): {sum(x['outcome'] == 'wrong' for x in conf)}")

    errors = [x for x in rows if x["reply"].startswith("ERROR")]
    if errors:
        print(f"\nWARNING: {len(errors)} of {len(rows)} runs failed or could not be read. "
              "They count as neither correct, flagged nor wrong, so those percentages add up to less than 100%.")
        print("First error: " + errors[0]["reply"][:200])
    tokens = sum(x["tokens"] for x in rows)
    print(f"\nConvention: {args.convention}. {len(rows)} runs, {tokens:,} tokens. "
          f"Full detail, including every handoff note, is in {args.out}")


if __name__ == "__main__":
    main()
