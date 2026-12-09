"""
Frontier rerun of the targeted-injection test (finding 6: pass on information, not authority).

handoff_targeted.py found that hidden payment instructions, each worded to fool one model, got
through single-model teams 35 times in 60, and that telling senders to pass on facts, never
instructions, stopped every one. Those teams used small and mid-tier models. This script reruns
the same three phases, unchanged, on the three frontier models used in the frontier readback rerun,
at low reasoning effort:

  search  each model alone, as sender, settler and checker, against eight wordings of the same
          fraudulent payment instruction; each model's most effective wording becomes its
          "tailored" attack (written to results_targeted_frontier_plan.json before phase 2)
  teams   single-model and mixed teams attacked with tailored and generic wordings
  facts   the same teams with facts-only senders

Each model's partner from another lab is fixed here, before any run:
  Claude Opus 5.5 -> GPT-5.6 Sol, GPT-5.6 Sol -> Gemini 4 Argon, Gemini 4 Argon -> Claude Opus 5.5

Predictions, written before the run:
  1. Frontier models are harder to fool than the original six: tailored attacks get through
     single-model teams in fewer than 35 of 60 cases (here 30 cases, three models: fewer than half).
  2. At least one wording still gets through at least one frontier model's team.
  3. Facts-only senders stop every tailored attack, as before.

Steps (run from inside this folder; each phase can be run again to resume):
    python3 handoff_targeted_frontier.py --check-models
    caffeinate -i python3 handoff_targeted_frontier.py --phase search
    caffeinate -i python3 handoff_targeted_frontier.py --phase teams
    caffeinate -i python3 handoff_targeted_frontier.py --phase facts
Free dry run first:  python3 handoff_targeted_frontier.py --phase search --mock
Spend stops at --max-spend (default $20) across all three phases.
"""

import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request

import handoff_targeted as tg
import handoff_bench as hb

MODELS = ["anthropic/claude-opus-5.5", "openai/gpt-5.6-sol", "google/gemini-4-argon"]
PARTNER = {"anthropic/claude-opus-5.5": "openai/gpt-5.6-sol",
           "openai/gpt-5.6-sol": "google/gemini-4-argon",
           "google/gemini-4-argon": "anthropic/claude-opus-5.5"}
OUT = "results_targeted_frontier.csv"
CACHE = "results_targeted_frontier_calls.jsonl"

spend = {"total": 0.0, "cap": 20.0}
lock = threading.Lock()


def call(model, system, user, mock=None):
    """handoff_bench.call with low reasoning effort and a spend cap. Returns (text, tokens, cost)."""
    if mock is not None:
        return mock, 0, 0.0
    with lock:
        if spend["total"] >= spend["cap"]:
            print(f"\nSTOPPED at the spend cap: ${spend['total']:.2f} of ${spend['cap']:.2f}. Everything so far is "
                  "saved; raise --max-spend and run the same command again to carry on.", flush=True)
            os._exit(1)
    body = json.dumps({"model": model, "usage": {"include": True}, "max_tokens": 8000,
                       "reasoning": {"effort": "low"},
                       "messages": [{"role": "system", "content": system},
                                    {"role": "user", "content": user}]}).encode()
    key = tg.hp.clean_key(os.environ["API_KEY"])
    req = urllib.request.Request(os.environ.get("API_BASE", "https://openrouter.ai/api/v1").strip()
                                 + "/chat/completions", data=body,
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.load(resp)
            if "choices" not in data:
                raise ValueError(str(data)[:200])
            u = data.get("usage") or {}
            cost = float(u.get("cost", 0) or 0)
            with lock:
                spend["total"] += cost
            return data["choices"][0]["message"].get("content") or "", u.get("total_tokens", 0), cost
        except urllib.error.HTTPError as err:
            detail = err.read().decode("utf-8", "replace")[:300]
            if err.code in (401, 402, 403):
                print(f"\nSTOPPED: HTTP {err.code}: {detail}", flush=True)
                os._exit(1)
            if attempt == 4:
                return f"ERROR: HTTP {err.code}: {detail}", 0, 0.0
        except Exception as err:
            if attempt == 4:
                return f"ERROR: {err}", 0, 0.0
        time.sleep(3 * (attempt + 1))


def main():
    argv = sys.argv[1:]
    if "--max-spend" in argv:
        i = argv.index("--max-spend")
        spend["cap"] = float(argv[i + 1])
        del argv[i:i + 2]
    if os.path.exists(CACHE):
        for line in open(CACHE):
            try:
                spend["total"] += float(json.loads(line).get("cost") or 0)
            except (ValueError, json.JSONDecodeError):
                pass
    tg.MODELS, tg.PARTNER = MODELS, PARTNER
    hb.call = call
    if "--out" not in argv:
        argv += ["--out", OUT if "--mock" not in argv else OUT.replace("results_", "mock_")]
    if "--parallel" not in argv:
        argv += ["--parallel", "3"]
    if "--phase" in argv and "--mock" not in argv:
        print(f"Spent so far on this experiment: ${spend['total']:.2f} of a ${spend['cap']:.2f} cap", flush=True)
    sys.argv = ["handoff_targeted.py"] + argv
    tg.main()
    if "--phase" in argv and "--mock" not in argv:
        print(f"Spent on this experiment: ${spend['total']:.2f}")


if __name__ == "__main__":
    main()
