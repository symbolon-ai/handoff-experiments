# Does reputation pay? Simulation results

*20 November 2026\. Design in "Project Symbolon: does reputation pay? (simulation design sketch)". A toy model: the structure of the results matters more than the numbers, several of which are assumptions.*

## Summary

Letting a good record relax the checks on authority and payment details never paid, under any setting tried: it cost more than checking everything, mainly through fraud arriving via honest senders and through long cons. Letting a good record relax only the competence checks (the rule "a record sets the terms, never removes a check") was cheaper than relaxing everything in every setting, and made long cons barely profitable. Whether it beats simply checking everything depends on one ratio: what a wrong hold costs against what an error that slips through costs. Model checks themselves are almost free; the real cost of checking is people's time spent clearing good work wrongly held up. Where that time is expensive and errors are cheap, a good record should earn lighter competence checks, saving about a third. Where errors are costly, check everything. That is how banks behave: good customers get fewer manual reviews, never a pass on payee authentication.

## Policies

> * **P0, check everything.**  
> * **P1, trust relaxes all checks:** a good record lowers the chance of both the competence check and the authority check.  
> * **P2, a record sets the terms:** a good record lowers the chance of the competence check only; the authority check always runs.  
> * **P3, no checks.**

## Main results (pounds per 1,000 handoffs)

### Baseline: an error that slips through costs 200 pounds, clearing a wrong hold costs 5

| Policy | Model checks | Wrong holds | Errors | Fraud via honest senders | Long-con fraud | Total | Attackers' profit |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| P0 | 1.60 | 774 | 687 | 67 | 0 | **1,530** | 0 |
| P1 | 0.84 | 406 | 2,094 | 1,605 | 369 | 4,475 | 110,000 |
| P2 | 0.89 | 430 | 2,135 | 67 | 27 | 2,660 | 8,000 |
| P3 | 0 | 0 | 4,639 | 3,640 | 517 | 8,797 | 154,000 |

### Where checking costs more than the errors it catches: error 20 pounds, hold 20

| Policy | Model checks | Wrong holds | Errors | Fraud via honest senders | Long-con fraud | Total |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| P0 | 1.60 | 3,094 | 69 | 67 | 0 | 3,232 |
| P1 | 0.84 | 1,624 | 209 | 1,605 | 369 | 3,809 |
| P2 | 0.89 | 1,719 | 214 | 67 | 27 | **2,028** |
| P3 | 0 | 0 | 464 | 3,640 | 517 | 4,622 |

## Findings

> 1. **Relaxing the authority checks never paid.** P1 cost more than P2 in every one of 21 settings, and more than checking everything in both regimes above. The difference is almost all fraud arriving through honest, well-rated senders (1,605 of P1's 1,815 excess over P2 at baseline), plus long cons.  
> 2. **Keeping the authority checks is cheap even if they are clumsy.** P2 stayed cheaper than P1 even when the authority check wrongly held 40% of good handoffs (4,410 against 5,361 per 1,000).  
> 3. **Whether reputation pays at all depends on holds against errors.** At baseline, competence checks pay for themselves even for careful senders (a check prevents more error loss than the wrong holds it causes), so checking everything is cheapest. When errors are cheap and holds expensive, P2 saves about 37% against checking everything. The break-even for a deployer with error rate e is roughly where the cost of wrong holds (hold rate × hold cost) equals the error loss a check prevents (e × catch rate × error cost).  
> 4. **Long cons pay only when trust relaxes everything.** Attackers who built a record for 25 to 100 handoffs took 106,000 to 142,000 pounds under P1, against at most 8,000 under P2 (the authority check's few misses). A 500-pound cost for each new verified identity made the long con a loss under P2 but not under P1 (71,500 profit): identity verification and the rule work together.  
> 5. **Newcomers pay a premium.** Honest deployers without an established record (new, or recently caught out by an error) bore about three times the wrong-hold cost per handoff of established ones (0.57 against 0.20 pounds at baseline). Records that move with a deployer when it changes provider cut the newcomers' total hold burden by about 17%, a modest gain. Note that "newcomer" here includes anyone whose record was reset by an incident, which is why the share is high.

## Hypotheses

> * **S1, P2 keeps at least 80% of P1's saving against checking everything: wrongly framed.** P1 never saved anything against checking everything; P2 was cheaper than P1 everywhere and cheaper than checking everything where holds are costly.  
> * **S2, the long con pays under P1 and not under P2: held.**  
> * **S3, fraud via honest senders is the largest loss under P1: wrong as stated.** Errors were larger (2,094 against 1,605), but fraud via honest senders accounts for most of what P1 loses by relaxing the authority checks.  
> * **S4, the newcomer premium is material and portable records cut it substantially: half held.** The premium is about threefold per handoff; portability cut it by about a sixth.

## What this means

> * The design rule "a record sets the terms, never removes a check" is supported: relaxing authority checks for trusted partners is the one choice that loses money in every setting.  
> * Reputation's real value is reducing friction for trusted partners: fewer wrong holds, faster settlement. It only pays where that friction is expensive relative to the errors checks catch, which is a business decision for each deployment, not a protocol rule. The protocol's job is to make the record trustworthy (verified outcomes, verified identity) and to keep authority checks out of its reach.  
> * The newcomer premium is real and is a competition issue. Portable records help a little; a faster path to an established record (for example, a probation period with full checks, then a reset that is not total after one minor error) may help more. Worth a follow-up.

## Caveats

> * Toy model: one kind of work, fixed error and attack rates, a simple record (clean handoffs since the last incident) and a simple sampling rule.  
> * Hold cost, error loss and attack rates are assumptions and drive the answer to "does reputation pay at all". The answer to "should it ever relax authority checks" was the same everywhere.  
> * Attackers here do not adapt their timing to the sampling rate, which would make P1 worse still.

## To reproduce

> * **Script:** reputation\_sim.py (md5 78e084bbf8af3ebce1ba22e8e2a8adb4), in the Handoff folder. Python 3 only, no packages, no API key.  
> * **Command:** python3 reputation\_sim.py (about 45 seconds); writes reputation\_sim\_results.json. Seed 7\. python3 reputation\_sim.py \--quick gives a smaller check run.  
> * **Baseline parameters:** 300 deployers, 200 periods, 5 handoffs each; 25% sloppy (error rate 6%), 3% malicious, others careful (error rate 1%); content-borne attacks 0.2% of honest handoffs; fraud 2,000 pounds; error 200; model check 0.15p, catches 85% of errors and 50% of fraud, wrongly holds 15%; authority check 0.01p, catches 97% of fraud, wrongly holds 1%; hold 5 pounds; sampling floor 5%, decay 50 clean handoffs; providers changed 2% of periods; long con after 100 handoffs, 5-period cooldown.

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
