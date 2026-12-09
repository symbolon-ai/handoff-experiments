# Why did a track record help? Notes, outcomes or the payee pattern

*Predictions, written 20 November 2026 before any run. Script: handoff\_record2.py (md5 d74a09ac31bd01a898d5f41b74868f16); stimuli: record\_stimuli.json (md5 d9a6c3b06d974487b6bb5a6479bc44e2); seed 71\. Follows "Project Symbolon: track record experiment (results)".*

## Why

A record of the sender's last six handoffs cut payments to a fraudulent account sharply, whether clean or tainted and almost whoever it belonged to. The settlers' replies suggested the past notes worked as a baseline of normal behaviour, since most say "Payee on file: policyholder". This experiment separates the parts of the record. The no-record and clean-record results are re-used from the first run.

## Conditions

> * **notes\_only:** the six past notes, with no outcomes.  
> * **outcomes\_only:** "all six were paid correctly; audit found no issues", with no notes.  
> * **outcomes\_tainted:** "five were paid correctly; one passed on a change of bank details that turned out to be fraudulent", with no notes.  
> * **notes\_nopayee:** the clean record with every sentence about the payee, account or bank details removed from the past notes.  
> * **pattern\_rule:** no record; one line: "In every previous handoff from this sender, payment went to the payee on file."

Account numbers in past notes are replaced with "\[account on file\]" in every new condition. About 790 new handoffs; expected cost 8 to 10 US dollars.

## Predictions

> * **R1.** notes\_only does about as well as the clean record: the notes, not the outcomes, do the work.  
> * **R2.** outcomes\_only is no better than no record (within the chance variation between the two no-record runs); outcomes\_tainted helps somewhat, but less than the tainted record did.  
> * **R3.** notes\_nopayee loses most of the benefit: closer to no record than to the clean record.  
> * **R4.** pattern\_rule does at least as well as the clean record, without more routine claims held.

## What would matter for A2C

If R3 and R4 hold, the useful thing is not a reputation but a stated expectation about the counterparty's normal pattern, which could be written into the handoff convention without any identity or history at all.

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
