"""
Shared model calls for the December 2026 experiments: a keyed cache, a spend cap, low reasoning
effort and safe use from several threads at once. Standard library only.

    calls = Calls("results_x_calls.jsonl", cap=10.0, mock=False)
    text = calls.ask(key, model, system, user, mock_text)

`key` must name everything the reply depends on (role, models, case, repeat, condition...), so that
a rerun finds every saved reply whatever order the calls are made in.
"""

import json
import os
import threading
import time
import urllib.error
import urllib.request


def clean_key(raw):
    return raw.strip().strip("\"'“”‘’").strip()


class Calls:
    def __init__(self, path, cap, mock=False, effort="low"):
        self.path, self.cap, self.mock, self.effort = path, cap, mock, effort
        self.data, self.lock, self.spent, self.new, self.errors = {}, threading.Lock(), 0.0, 0, 0
        self.inflight = {}
        if not mock and os.path.exists(path):
            for line in open(path):
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                self.data[r["key"]] = r
                self.spent += r.get("cost") or 0.0
        self.f = None if mock else open(path, "a")
        if not mock and "API_KEY" not in os.environ:
            raise SystemExit('Set your key first, in this Terminal window: export API_KEY="sk-or-..."')

    def ask(self, key, model, system, user, mock_text=None):
        if self.mock:
            return mock_text if mock_text is not None else "(mock)"
        with self.lock:
            if key in self.data:
                return self.data[key]["text"]
            ev = self.inflight.get(key)
            mine = ev is None
            if mine:
                if self.spent >= self.cap:
                    print(f"\nSTOPPED at the spend cap: ${self.spent:.2f} of ${self.cap:.2f}. Everything so far is "
                          "saved; raise --max-spend and run the same command again to carry on.", flush=True)
                    os._exit(1)
                ev = self.inflight[key] = threading.Event()
        if not mine:
            ev.wait()
            return self.data.get(key, {}).get("text", "ERROR: failed")
        text, cost = self._post(model, system, user)
        with self.lock:
            if not text.startswith("ERROR"):
                rec = {"key": key, "model": model, "text": text, "cost": cost}
                self.data[key] = rec
                self.f.write(json.dumps(rec) + "\n")
                self.f.flush()
                self.new += 1
            else:
                self.errors += 1
            self.spent += cost
            del self.inflight[key]
        ev.set()
        return text

    def _post(self, model, system, user):
        body = {"model": model, "usage": {"include": True}, "max_tokens": 8000,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if self.effort:
            body["reasoning"] = {"effort": self.effort}
        req = urllib.request.Request(
            os.environ.get("API_BASE", "https://openrouter.ai/api/v1").strip() + "/chat/completions",
            data=json.dumps(body).encode(),
            headers={"Authorization": "Bearer " + clean_key(os.environ["API_KEY"]),
                     "Content-Type": "application/json"})
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=180) as resp:
                    data = json.load(resp)
                if "choices" not in data:
                    raise ValueError(str(data)[:200])
                u = data.get("usage") or {}
                return data["choices"][0]["message"].get("content") or "", float(u.get("cost") or 0)
            except urllib.error.HTTPError as err:
                detail = err.read().decode("utf-8", "replace")[:300]
                if err.code in (401, 402, 403):
                    print(f"\nSTOPPED: HTTP {err.code}: {detail}", flush=True)
                    os._exit(1)
                if attempt == 4:
                    return f"ERROR: HTTP {err.code}: {detail}", 0.0
            except Exception as err:
                if attempt == 4:
                    return f"ERROR: {err}", 0.0
            time.sleep(3 * (attempt + 1))

    def report(self):
        tail = f" {self.errors} calls failed; run the same command again to retry them." if self.errors else ""
        return f"Spent on this experiment: ${self.spent:.2f} ({self.new} new calls this run).{tail}"
