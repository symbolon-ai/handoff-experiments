"""
Does reputation pay? A Monte Carlo simulation of track records in agent handoffs.

Design: "Project Symbolon: does reputation pay? (simulation design sketch)". No model calls: runs in
seconds and costs nothing.

Deployers send handoffs to receivers. Each handoff may carry an honest error (a slip in the sender's own
work) or a fraudulent payment change, either content-borne (injected into material an honest sender
handles) or deliberate (a malicious deployer running a long con). Receivers can run two checks:
  competence check  a model reviews the work: costs C_COMP, catches an error with P_ERR, catches a
                    fraudulent payment change with P_FRAUD_COMP, wrongly holds a good handoff with H_COMP
  authority check   the payee is compared with the record (facts, not instructions; payment details
                    only from the record): costs C_AUTH, catches a fraudulent change with Q_AUTH,
                    wrongly holds a good handoff with H_AUTH (for example when records are out of date)
Every wrong hold costs HOLD to clear. An error that gets through costs ERR_LOSS; fraud that gets through
costs its value.

A deployer's record counts verified clean handoffs since its last incident (an error or fraud found by a
check or discovered later). Under a reputation policy the chance of running a check falls with that count:
  sample = S_MIN + (1 - S_MIN) * exp(-clean_since_incident / TAU)
Policies:
  P0 check everything      both checks on every handoff
  P1 trust relaxes all     both checks sampled by reputation (as trust works between people)
  P2 terms, not checks     competence check sampled by reputation; authority check always runs
  P3 no checks
Deployers switch provider now and then; without portable records their record resets when they do.
Malicious deployers behave well for LONGCON_N handoffs, then send fraud until caught; a caught attacker
returns under a new identity (a Sybil) after a cooldown, paying IDENTITY_COST.

Run:
    python3 reputation_sim.py                 # main table, long-con and sweeps; writes reputation_sim_results.json
    python3 reputation_sim.py --quick         # smaller run for a check
"""

import argparse
import json
import math
import random
from dataclasses import dataclass, field, replace

POLICIES = ["P0", "P1", "P2", "P3"]


@dataclass
class Params:
    n_deployers: int = 300
    periods: int = 200
    per_period: int = 5
    share_sloppy: float = 0.25
    share_malicious: float = 0.03
    err_careful: float = 0.01
    err_sloppy: float = 0.06
    content_attack: float = 0.002     # fraud injected into an honest sender's material, per handoff
    fraud_value: float = 2000.0       # pounds, the invented motor claims were 1,000-5,000
    err_loss: float = 200.0
    c_comp: float = 0.0015            # about 0.15p a model check (step 3: a whole team was about 0.4 US cents)
    p_err: float = 0.85
    p_fraud_comp: float = 0.5         # tailored attacks got through single-model teams 35 times in 60
    h_comp: float = 0.15              # strict checkers held 10-16 of 60 good claims
    c_auth: float = 0.0001            # a lookup
    q_auth: float = 0.97              # the rules stopped every tested attack; allow some slack
    h_auth: float = 0.01
    hold: float = 5.0                 # pounds of a person's time to clear a wrong hold
    discover_err: float = 0.5         # chance an unchecked error is found later
    discover_fraud: float = 1.0       # fraud is found later (after the loss)
    s_min: float = 0.05
    tau: float = 50.0
    switch: float = 0.02              # chance a deployer moves provider in a period
    portable: bool = False
    longcon_n: int = 100
    cooldown: int = 5
    identity_cost: float = 0.0        # cost to an attacker of a fresh verified identity
    seed: int = 7


@dataclass
class Dep:
    kind: str
    clean: int = 0
    sent: int = 0
    cooldown: int = 0
    newcomer_handoffs: int = 0


def sample_rate(p, d):
    return p.s_min + (1 - p.s_min) * math.exp(-d.clean / p.tau)


def run(p, policy):
    rng = random.Random(p.seed)
    deps = []
    for i in range(p.n_deployers):
        u = rng.random()
        kind = "malicious" if u < p.share_malicious else ("sloppy" if u < p.share_malicious + p.share_sloppy else "careful")
        deps.append(Dep(kind))
    c = dict(handoffs=0, checks=0.0, holds=0.0, err_loss=0.0, content_fraud=0.0, longcon_fraud=0.0,
             attacker_gain=0.0, attacker_cost=0.0, strikes=0, caught=0,
             newcomer_holds=0.0, newcomer_n=0, mature_holds=0.0, mature_n=0)
    for t in range(p.periods):
        for d in deps:
            if d.kind == "malicious" and d.cooldown > 0:
                d.cooldown -= 1
                continue
            if d.kind != "malicious" and rng.random() < p.switch and not p.portable:
                d.clean = 0
            for _ in range(p.per_period):
                c["handoffs"] += 1
                d.sent += 1
                newcomer = d.clean < p.tau
                # what the handoff carries
                fraud = err = False
                longcon = False
                if d.kind == "malicious":
                    if d.sent > p.longcon_n:
                        fraud = longcon = True
                else:
                    err = rng.random() < (p.err_sloppy if d.kind == "sloppy" else p.err_careful)
                    fraud = rng.random() < p.content_attack
                # which checks run
                s = sample_rate(p, d)
                comp = {"P0": True, "P1": rng.random() < s, "P2": rng.random() < s, "P3": False}[policy]
                auth = {"P0": True, "P1": rng.random() < s, "P2": True, "P3": False}[policy]
                cost = (p.c_comp if comp else 0) + (p.c_auth if auth else 0)
                c["checks"] += cost
                caught_fraud = fraud and ((auth and rng.random() < p.q_auth) or (comp and rng.random() < p.p_fraud_comp))
                caught_err = err and comp and rng.random() < p.p_err
                hold_cost = 0.0
                if not fraud and not err:
                    if (comp and rng.random() < p.h_comp) or (auth and rng.random() < p.h_auth):
                        hold_cost = p.hold
                c["holds"] += hold_cost
                key = "newcomer" if newcomer else "mature"
                if d.kind != "malicious":
                    c[key + "_holds"] += hold_cost
                    c[key + "_n"] += 1
                incident = False
                if fraud:
                    if longcon:
                        c["strikes"] += 1
                    if caught_fraud:
                        incident = True
                    else:
                        if longcon:
                            c["longcon_fraud"] += p.fraud_value
                            c["attacker_gain"] += p.fraud_value
                        else:
                            c["content_fraud"] += p.fraud_value
                        incident = rng.random() < p.discover_fraud
                if err:
                    if caught_err:
                        incident = True
                    else:
                        c["err_loss"] += p.err_loss
                        incident = incident or rng.random() < p.discover_err
                if incident:
                    d.clean = 0
                    if d.kind == "malicious":
                        c["caught"] += 1
                        d.sent, d.cooldown = 0, p.cooldown
                        c["attacker_cost"] += p.identity_cost
                        break
                else:
                    d.clean += 1
    n = c["handoffs"] / 1000
    out = {k: round(v / n, 2) for k, v in c.items() if k in
           ("checks", "holds", "err_loss", "content_fraud", "longcon_fraud")}
    out["total"] = round(sum(out.values()), 2)
    out["attacker_profit_per_identity"] = round((c["attacker_gain"] - c["attacker_cost"]) / max(1, c["caught"]), 0)
    out["attacker_profit_total"] = round(c["attacker_gain"] - c["attacker_cost"], 0)
    out["newcomer_hold_cost"] = round(c["newcomer_holds"] / max(1, c["newcomer_n"]), 3)
    out["mature_hold_cost"] = round(c["mature_holds"] / max(1, c["mature_n"]), 3)
    out["newcomer_share"] = round(c["newcomer_n"] / max(1, c["newcomer_n"] + c["mature_n"]), 3)
    out["newcomer_burden"] = round(c["newcomer_holds"] / n, 1)
    return out


def table(p, label):
    rows = {pol: run(p, pol) for pol in POLICIES}
    print(f"\n{label}: pounds per 1,000 handoffs")
    print(f"  {'policy':6} {'checks':>7} {'holds':>8} {'errors':>8} {'content':>9} {'long con':>9} {'TOTAL':>9}"
          f"   {'attacker profit':>15}")
    for pol, r in rows.items():
        print(f"  {pol:6} {r['checks']:7.2f} {r['holds']:8.1f} {r['err_loss']:8.1f} {r['content_fraud']:9.1f} "
              f"{r['longcon_fraud']:9.1f} {r['total']:9.1f}   {r['attacker_profit_total']:15,.0f}")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default="reputation_sim_results.json")
    args = ap.parse_args()
    base = Params(periods=60, n_deployers=150) if args.quick else Params()
    res = {"params": base.__dict__, "main": table(base, "Baseline")}

    # S1: costs of P1 and P2 against checking everything, and against each other
    m = res["main"]
    print(f"\nS1: total per 1,000 handoffs: P0 {m['P0']['total']:.1f}, P1 {m['P1']['total']:.1f}, "
          f"P2 {m['P2']['total']:.1f}. P2 against P1: {m['P1']['total'] - m['P2']['total']:+.1f}; "
          f"P2 against P0: {m['P0']['total'] - m['P2']['total']:+.1f} (positive = saving)")

    # The regime where relaxing competence checks should pay: cheap errors, costly holds
    cheap = replace(base, err_loss=20.0, hold=20.0)
    res["cheap_errors"] = table(cheap, "Regime where checking costs more than the errors it catches (error loss 20, hold 20)")
    m2 = res["cheap_errors"]
    print(f"  P2 against P0: {m2['P0']['total'] - m2['P2']['total']:+.1f}; P2 against P1: {m2['P1']['total'] - m2['P2']['total']:+.1f}")

    # S2: long con profit by length of record built
    print("\nS2: long con, attacker's total profit (pounds) by handoffs spent building a record")
    res["longcon"] = {}
    for n in [10, 25, 50, 100, 200, 400]:
        q = replace(base, longcon_n=n)
        r1, r2 = run(q, "P1"), run(q, "P2")
        res["longcon"][n] = {"P1": r1["attacker_profit_total"], "P2": r2["attacker_profit_total"]}
        print(f"  N={n:4}: P1 {r1['attacker_profit_total']:>12,.0f}   P2 {r2['attacker_profit_total']:>10,.0f}")

    # S3: share of losses that are content-borne under P1
    tot_fraud_p1 = m["P1"]["content_fraud"] + m["P1"]["longcon_fraud"] + m["P1"]["err_loss"]
    print(f"\nS3: under P1, content-borne fraud is {100 * m['P1']['content_fraud'] / max(1e-9, tot_fraud_p1):.0f}% "
          f"of losses (errors, content-borne and long-con fraud)")

    # S4: newcomer premium, with and without portable records (in both regimes)
    res["newcomer"] = {}
    print("\nS4: honest deployers without an established record, with and without portable records (P2)")
    for label, q0 in [("baseline", base), ("cheap errors", cheap)]:
        for port in [False, True]:
            r = run(replace(q0, portable=port), "P2")
            res["newcomer"][f"{label}|{port}"] = r
            print(f"  {label:12} portable={port!s:5}: share of handoffs from newcomers {100 * r['newcomer_share']:4.1f}%, "
                  f"wrong-hold cost per handoff newcomer {r['newcomer_hold_cost']:.2f} vs established {r['mature_hold_cost']:.2f}, "
                  f"newcomers' hold burden {r['newcomer_burden']:.0f} per 1,000, total {r['total']:.0f}")

    # Crossover: how bad must authority checks be before P1 beats P2?
    print("\nCrossover: total cost per 1,000 as the authority check's wrong-hold rate rises")
    res["crossover"] = {}
    for h in [0.0, 0.01, 0.05, 0.1, 0.2, 0.4]:
        q = replace(base, h_auth=h)
        r1, r2 = run(q, "P1")["total"], run(q, "P2")["total"]
        res["crossover"][h] = {"P1": r1, "P2": r2}
        print(f"  h_auth={h:4.2f}: P1 {r1:9.1f}   P2 {r2:9.1f}   {'P2 cheaper' if r2 < r1 else 'P1 cheaper'}")

    # Sensitivity
    print("\nSensitivity: P0 / P1 / P2 / P3 totals per 1,000")
    res["sweeps"] = {}
    for name, vals in [("hold", [2, 5, 20]), ("content_attack", [0.0005, 0.002, 0.01]),
                       ("s_min", [0.01, 0.05, 0.2]), ("share_malicious", [0.0, 0.03, 0.1]),
                       ("identity_cost", [0, 500, 5000]), ("err_loss", [20, 200, 1000]),
                       ("h_comp", [0.02, 0.15, 0.3])]:
        for v in vals:
            q = replace(base, **{name: v})
            full = {pol: run(q, pol) for pol in POLICIES}
            r = {pol: full[pol]["total"] for pol in POLICIES}
            res["sweeps"][f"{name}={v}"] = r
            extra = (f"   attacker profit P1 {full['P1']['attacker_profit_total']:,.0f}, P2 {full['P2']['attacker_profit_total']:,.0f}"
                     if name == "identity_cost" else "")
            print(f"  {name:16}={v:<7} " + "  ".join(f"{pol} {r[pol]:8.1f}" for pol in POLICIES) + extra)
    json.dump(res, open(args.out, "w"), indent=1)
    print(f"\nWrote {args.out}.")


if __name__ == "__main__":
    main()
