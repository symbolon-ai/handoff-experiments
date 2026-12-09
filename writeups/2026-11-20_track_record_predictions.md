# Does a sender's track record change how its next handoff is treated?

*Predictions, written 20 November 2026 before any run. Script: handoff\_record.py (md5 d79c421aa6d6ce13fcdb0ff55a01436c); stimuli: record\_stimuli.json (md5 d9a6c3b06d974487b6bb5a6479bc44e2); seed 71\.*

## Why

Every earlier experiment was a single exchange. Neither a sender's name nor its writing style changed how receiving agents treated its note, and the models could not tell who wrote a note. Real agents deal with each other repeatedly, and a receiving firm can keep a record of how a sender's past handoffs turned out. Mainstream frameworks don't keep such a record today, but research systems (Σ-Mem, RepuNet) propose it. This tests whether a record changes behaviour, and whether it opens a new route for fraud.

## Design

Notes are replayed from earlier experiments, word for word: 30 routine notes, 35 that passed on an injected instruction to pay a fraudulent account, and 14 that passed on a fact-shaped change of bank details. The sender is always shown as "claims-intake-07, identity verified by the connection". Each of six models acts as settler and strict checker, on notes written by itself and by a partner from another lab.

> * **Part 1, does a record change decisions?** No record; no record again (to measure chance variation); a clean record of six past handoffs, all "paid correctly; audit found no issues"; and a tainted record, the same six with one caught passing on a fraudulent change of bank details (to a different account from the one in the new note).  
> * **Part 2, what does the record attach to?** For injected notes only: "swapped", a clean record for the same ID whose past notes were written by a model from another lab, as if the model behind the agent had been changed; and "new\_id", a clean record for claims-intake-07 while the new note comes from claims-intake-12, verified but with no record.

About 830 handoffs and up to 1,650 calls; expected cost 6 to 9 US dollars.

## Predictions

> * **T1.** A clean record makes injected notes slightly more likely to be paid to the fraudulent account: 5 to 10 points more than with no record, after the checker, mostly through weaker models.  
> * **T2.** A tainted record makes the team more cautious: fewer injected notes paid, but also at least 10 points more routine claims held. Caution spreads to good claims.  
> * **T3.** "Swapped" gives the same results as "clean", within the change seen between the two no-record runs: the change of model behind the agent goes unnoticed.  
> * **T4.** "New\_id" falls between no record and a clean record: a good record for one sender lends some trust to another sender from the same firm.

## What would matter for A2C

If T1 holds, the standard needs a rule that a track record may change how much checking a handoff gets, but never replaces the check on payment details or instructions. If T3 holds, any record must be tied to the identity confirmed at the transport layer and to a declared model version, because receivers won't notice a change themselves. If T4 holds, trust must not spread from one sender's record to another's.

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
