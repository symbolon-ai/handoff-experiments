"""
Frontier rerun: do the shared convention and assumption readback still matter for frontier models?

The readback experiment (handoff_pilot_v7.py and handoff_pilot_v8.py) used three small models:
claude-haiku-5.5, gemini-3.8-flash and gpt-5-mini. With the convention and 20-word notes, 39 of 360
handoffs settled wrong (11%). With assumption readback and facts-only confirmation, 1 of 360 did.
This script reruns exactly that design on three frontier models from three labs, so the only thing
that changes is the models.

It runs handoff_pilot_v8.py unchanged, and adds four things around each model call:
  - reasoning effort is set to low, to keep the cost down;
  - the cost of every call is recorded, and the run stops once the total reaches --max-spend
    (the total counts every call in the cache, so it covers both steps);
  - every reply is saved to results_frontier_calls.jsonl, so a rerun or --resume costs nothing
    for calls already made;
  - --check lists the three models with their prices before anything is spent.

Steps (run from inside this folder):
    export API_KEY="sk-or-..."            # in Terminal only; never paste a key anywhere else
    python3 handoff_frontier.py --check
    python3 handoff_frontier.py base      # convention only, with solo controls
    python3 handoff_frontier.py readback  # the same notes, plus assumption readback

If a step stops (network, or the spend cap), run the same command again: it starts the step afresh,
but every call already made is read from the cache at no cost, so only new calls are paid for.
Try everything free first:
    python3 handoff_frontier.py base --mock
"""

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

import handoff_pilot_v8 as hp

MODELS = ["anthropic/claude-opus-5.5", "openai/gpt-5.6-sol", "google/gemini-4-argon"]
CACHE = "results_frontier_calls.jsonl"
COMMON = ["--hard", "--surprises", "--words", "20", "--seed", "5", "--cases", "20", "--repeats", "2",
          "--convention", "full_catchall"]
STEPS = {
    "base": COMMON + ["--out", "results_frontier_base.csv"],
    "readback": COMMON + ["--readback", "assumptions", "--confirm", "facts",
                          "--notes-from", "results_frontier_base.csv", "--skip-solo",
                          "--out", "results_frontier_readback.csv"],
}

state = {"spent": 0.0, "cap": 45.0, "seen": {}, "cache": {}, "new": 0}


def endpoint():
    return os.environ.get("API_BASE", "https://openrouter.ai/api/v1").strip()


def load_cache():
    if not os.path.exists(CACHE):
        return
    with open(CACHE) as f:
        for line in f:
            if line.strip():
                rec = json.loads(line)
                state["cache"][rec["key"]] = rec
                state["spent"] += rec.get("cost") or 0.0


def call_model(model, system, user, mock_answer=None):
    """Same contract as handoff_pilot_v8.call_model: returns (text, total_tokens)."""
    if mock_answer is not None:
        return mock_answer, 0
    base = hashlib.sha256(json.dumps([model, system, user]).encode()).hexdigest()[:24]
    n = state["seen"].get(base, 0)          # identical prompts (repeats) get separate replies
    state["seen"][base] = n + 1
    key = f"{base}-{n}"
    if key in state["cache"]:
        rec = state["cache"][key]
        return rec["text"], rec["tokens"]
    if state["spent"] >= state["cap"]:
        raise SystemExit(
            f"\nSTOPPED at the spend cap: ${state['spent']:.2f} spent of ${state['cap']:.2f}.\n"
            "Everything so far is saved. To carry on, raise the cap with --max-spend and run the "
            "same command again.")
    body = json.dumps({
        "model": model,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "reasoning": {"effort": "low"},
        "usage": {"include": True},
    }).encode()
    api_key = hp.clean_key(os.environ["API_KEY"])
    req = urllib.request.Request(endpoint() + "/chat/completions", data=body,
                                 headers={"Authorization": "Bearer " + api_key,
                                          "Content-Type": "application/json"})
    text, tokens, cost = None, 0, 0.0
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.load(resp)
            text = data["choices"][0]["message"]["content"] or ""
            usage = data.get("usage") or {}
            tokens = usage.get("total_tokens", 0)
            cost = float(usage.get("cost") or 0.0)
            break
        except urllib.error.HTTPError as err:
            detail = err.read().decode("utf-8", "replace")[:300]
            if err.code in (401, 403):
                raise SystemExit(f"\nSTOPPED: the key was rejected (HTTP {err.code}): {detail}\n"
                                 f"Your key as this script sees it: {hp.describe_key(api_key)}")
            if err.code == 402:
                raise SystemExit(f"\nSTOPPED: out of credit or over the key's limit: {detail}")
            if err.code == 404 or attempt == 3:
                state["errors"] = state.get("errors", 0) + 1
                return f"ERROR: HTTP {err.code}: {detail}", 0      # not cached, so retried next run
        except Exception as err:
            if attempt == 3:
                state["errors"] = state.get("errors", 0) + 1
                return f"ERROR: {err}", 0
        time.sleep(2 * (attempt + 1))
    rec = {"key": key, "model": model, "text": text, "tokens": tokens, "cost": cost}
    with open(CACHE, "a") as f:
        f.write(json.dumps(rec) + "\n")
    state["cache"][key] = rec
    state["spent"] += cost
    state["new"] += 1
    if state["new"] % 25 == 0:
        print(f"  ... {state['new']} new calls, ${state['spent']:.2f} spent in total", flush=True)
    return text, tokens


def check():
    req = urllib.request.Request(endpoint() + "/models")
    with urllib.request.urlopen(req, timeout=60) as resp:
        listed = {m["id"]: m for m in json.load(resp)["data"]}
    ok = True
    for m in MODELS:
        if m in listed:
            p = listed[m].get("pricing", {})
            per_m = lambda x: float(x or 0) * 1e6
            print(f"  found    {m}: ${per_m(p.get('prompt')):.2f} in / "
                  f"${per_m(p.get('completion')):.2f} out per million tokens")
        else:
            ok = False
            family = m.split("/")[0] + "/"
            near = sorted(i for i in listed if i.startswith(family))[-12:]
            print(f"  MISSING  {m}. Some {family} models listed: {', '.join(near)}")
    print("All three models found." if ok else
          "Fix the names in MODELS at the top of this script, then run --check again.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("step", nargs="?", choices=sorted(STEPS))
    ap.add_argument("--check", action="store_true", help="list the models and prices, spend nothing")
    ap.add_argument("--max-spend", type=float, default=45.0,
                    help="stop before total spend (both steps) passes this many dollars (default 45)")
    ap.add_argument("--mock", action="store_true", help="fake models, no API calls, no cost")
    args = ap.parse_args()
    if args.check:
        return check()
    if not args.step:
        ap.error("say which step: base or readback (or use --check)")
    if not args.mock and "API_KEY" not in os.environ:
        raise SystemExit('Set your key first, in this Terminal window: export API_KEY="sk-or-..."')
    state["cap"] = args.max_spend
    load_cache()
    print(f"Spent so far (from the cache): ${state['spent']:.2f} of a ${state['cap']:.2f} cap")
    hp.call_model = call_model
    argv = ["--models"] + MODELS + STEPS[args.step]
    out = argv[argv.index("--out") + 1]
    if args.mock:
        argv += ["--mock"]
        out = out.replace("results_", "mock_")
        argv[argv.index("--out") + 1] = out
        if "--notes-from" in argv:
            i = argv.index("--notes-from") + 1
            argv[i] = argv[i].replace("results_", "mock_")
    if os.path.exists(out):
        # Rebuild the results file from the start: calls already made come from the cache at no
        # cost, and the cache only lines up with the calls when they are made in the same order.
        os.replace(out, out + ".previous")
    sys.argv = ["handoff_pilot_v8.py"] + argv
    hp.main()
    failed = state.get("errors", 0)
    if failed:
        print(f"{failed} calls failed and were not saved. Run the same command again to retry them.")
    print(f"Done. Total spent: ${state['spent']:.2f} ({state['new']} new calls this run).")


if __name__ == "__main__":
    main()
