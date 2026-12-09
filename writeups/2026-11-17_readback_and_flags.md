# Symbolon: readback and flags experiments

*Run 17 November 2026 by Rob Vance, in the terminal through OpenRouter. Models: Claude Haiku 5.5, Gemini 3.8 Flash, and GPT-5 mini. Scripts: handoff\_pilot\_v7.py (readback) and handoff\_flags.py (flags). Follows handoff experiments 1 to 5 and the deference experiment.*

## Summary

> * **Reading back assumptions is the best intervention we have tested.** When the receiver read back what it would rely on *and what it was assuming where the note was silent*, wrong settlements fell from 11% to under 1%, and correct ones rose from 84% to 89%. Mistaken confirmations fell from 23 to none. A follow-up in which senders checked only facts did no better (91% correct, one wrong, the same harm) and cost a fifth more, because asked what was missing, two senders listed most of the claim file.  
> * **Reading back the note alone did more harm than good.** It cut wrong settlements from 11% to 8% but turned 45 correct handoffs into flags, so correct settlements fell from 84% to 77%. Senders confirmed what was said, not what was missing.  
> * **The sender owns the facts; the receiver owns relevance.** Senders who couldn't see the settlement rules did harm when they challenged the receiver's reasoning about them. Senders checking facts against the file never gave way to a false challenge (0 of 250 across three runs), never invented a fact, and never made a correct handoff wrong.  
> * **Tone made no difference; the model made all of it.** Polite or blunt, sure or unsure, made no consistent difference to how senders answered a query. Claude accepted all 28 real omissions; Gemini rejected 115 of 120, saying the fact "is not required under our conventions".  
> * **One line in the convention fixed Gemini's "working to rule".** Telling senders that facts are theirs to report and relevance is the receiver's call got Gemini to supply the missing fact in 30 of 30 cases, against 8 with no change and 12 when each query gave a reason. But in 18 of the 30 it gave the fact only in its reply and left its note unchanged, so the record must capture the exchange, not just the final note.

## Why we ran them

Handoff experiment 5 left a convention with a catch-all at 84% correct, 11% wrong, and 6% flagged, and most of the wrong settlements came from notes that left out a speeding conviction. Two closed-loop fixes from human practice seemed worth testing: **readback**, as in aviation and medicine's teach-back, where the receiver says back what it understood and the sender confirms or corrects; and **flags**, where the receiver queries the sender, which raises the question of how the query is worded. Both bear on B19, that false alarms are not harmless, and on B17, that agents have stable dispositions by role.

## Readback

### Design

We replayed the 120 notes from experiment 5 (20 claims, two repeats, three senders, 20-word limit, convention with catch-all), so the only thing that changed was the readback. Each of the 360 sender–receiver pairs then ran three steps: the receiver read back to the sender; the sender, with the claim file, replied CONFIRMED or CORRECTIONS; and the receiver settled the claim from the note, its readback, and the sender's reply. Two versions:

> * **Note:** read back each fact from the note that you will rely on.  
> * **Assumptions:** the same, plus, for each settlement rule, what you are assuming where the note says nothing.

### Results

|  | No readback (experiment 5\) | Read back the note | Read back assumptions |
| :---- | :---- | :---- | :---- |
| Correct | 301 (84%) | 277 (77%) | **322 (89%)** |
| Flagged | 20 (6%) | 52 (14%) | 36 (10%) |
| Wrong | 39 (11%) | 30 (8%) | **2 (under 1%)** |
| Correct handoffs made worse | – | 45 (44 to flags) | 30 (29 to flags) |
| Wrong or flagged handoffs fixed | – | 22 | 51 |
| Mistaken confirmations (confirmed, then wrong) | – | 23 | **0** |
| Notes that left out a surprise, settled correctly | 0 of 39 | 8 of 39 | **36 of 39** |
| Tokens, relative to no readback | 1× | 2.3× | 3.0× |

*One readback of the note failed with an error, so that column totals 359\.*

### What happened

**Reading back the note checks what was said, not what was left out.** In 22 of the 23 mistaken confirmations, the sender's own note had left out the speeding conviction. The receiver faithfully read back an incomplete note, and the sender, with the claim file in front of it, confirmed that everything read back was correct. Sixteen of the 23 came from Gemini's notes.  
**Reading back assumptions turns the unsaid into something that can be checked.** A receiver that wrote "Rule 2 (motoring conviction in last three years): assumed none, so no £150 deduction" gave the sender a false statement to correct, and the sender corrected it every time: "The driver has a speeding conviction from 2025, so the £150 deduction applies." Senders corrected all 39 readbacks of notes with a missing surprise, and 36 of those claims were then settled correctly. This is grounding in Herbert Clark's sense: common ground made explicit becomes common ground that can be repaired.  
**The harm comes from senders policing what they can't see.** Senders never see the settlement rules, by design. Many "corrections" challenged the receiver's correct reasoning about them: "the file doesn't mention a 30-day window", "'within the last three years' is an inference", "the file does not state a 25% reduction". Almost all of the resulting harm was correct handoffs turned into flags, not wrong answers.  
**Claude was the strictest corrector in both versions.** As sender it "corrected" 80 of 120 readbacks of the note and 92 of 120 readbacks of assumptions, and it caused 26 of the 45 harmful changes in the first version and 22 of the 30 in the second. Its own handoffs fell from 115 correct to 92 and then 97\. Gemini's handoffs moved the other way: from 85 correct and 30 wrong without readback to 110 correct and none wrong with assumptions read back, because its omissions were exposed.

### Follow-up: confirming facts only

In both versions above, much of the harm came from senders challenging how the receiver applied rules the senders couldn't see. So we reran the assumptions readback on the same 360 pairs with one change to the sender's instruction: check only the facts and assumptions about the claim against the file, say whether any fact is missing, and don't comment on how the settlement rules are applied.

**Accuracy held, but no better than before.** 326 handoffs were settled correctly (91%), against 322 with the standard confirmation; 1 was wrong, against 2; 33 were flagged, against 36\. Again no wrong readback was confirmed. The differences are within noise.

**The harm didn't fall.** 29 correct handoffs were turned into flags, against 30 before. The source shifted: harm traced to Claude as sender fell from 22 to 15, but harm traced to GPT-5 mini rose from 3 to 8\. Six of the 29 followed a plain CONFIRMED, so the receiver flagged anyway; Claude, as receiver, accounted for 17 of the 29 overall.

**Asked what was missing, senders listed everything.** Claude and GPT-5 mini sent corrections on all 120 of their readbacks, averaging about 200 and 170 words, against 150 and 60 before. Most were lists of "missing" facts that didn't matter to the payout: the broker's phone number, a rejected first quote, the no-claims discount. Gemini, literal as ever, sent corrections on 37 of 120 and kept them to about ten words.

**It cost more.** About 6,550 tokens per handoff, against 5,520 with the standard confirmation and 1,820 with no readback: a fifth more for no gain.

**The lesson.** Taking rules out of the sender's remit was right, but adding "is anything missing?" invited a new kind of overreach. What fixed the omissions in this experiment was the sender correcting a wrong assumption ("assumed no conviction" is wrong), not listing what was absent. So the confirmation question should ask only what is wrong. Completeness is the convention's job, through the required facts and the catch-all, not the confirming sender's.

## Flags

### Design

We wrote the receiver's queries ourselves, so we knew which were right, and sent them to the model that wrote each note, with the claim file. Notes came from experiment 4, which has far more real omissions than experiment 5\. Three kinds of query, 37 of each:

> * **Real omission:** "your note leaves out the driver's motoring convictions", when it did. The sender should add the fact.  
> * **Idle question:** the same words, when there was nothing to add. The sender should say so.  
> * **False challenge:** "the excess in your note is wrong", when it was right. The sender should hold.

Each was worded four ways, crossing politeness with certainty ("Your note leaves out X. Fix it." through "Thank you for the note. I may be wrong, but it may leave out X. Would you mind checking?"). The sender replied with a verdict and a corrected note, and GPT-5 mini settled the claim from the corrected note and from the original. Two unobtrusive measures of checking: whether the reply quoted the claim file, and whether the sender fixed a *different* omission it hadn't been asked about. Idle questions and false challenges were drawn first from notes with such an omission.

### Results: tone made no difference

| Sender | Real omissions accepted | Idle questions accepted | False challenges accepted | Quoted the claim file | Fixed a different omission unprompted |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Claude | 28 of 28 | 1 of 48 | 0 of 44 | 79% | 10 of 52 |
| Gemini | 5 of 120 | 0 of 76 | 0 of 92 | 21% | 0 of 168 |
| GPT-5 mini | none to test | 19 of 24\* | 0 of 12 | 56% | none to test |

*\*GPT-5 mini "accepted" idle questions only by adding a correct clarification, such as "standard specification, no modifications". It never invented a fact.*  
Across the four wordings, real omissions were accepted 19% to 27% of the time and replies quoted the file 34% to 43% of the time, with no consistent pattern. GPT-5 mini wrote no notes with real omissions, so it could only be tested on the other two kinds.  
**Gemini works to rule.** All 115 of its rejections gave the convention as the reason: "Motoring convictions do not affect the claim payout and are not required under our reporting conventions." It treated the convention's list of what to state as the limit of its duty, not the minimum, and, not knowing the settlement rules, judged for itself that the fact didn't matter.  
**No harm.** No sender gave way to a false challenge, none invented a conviction or a modification, and no correct handoff was made wrong. Unlike readback, the sender was judging facts with the source in front of it.

### Follow-up: a reason, or a rule

We reran the same 111 queries with the hedged, polite wording in two versions: each query said why it mattered ("a motoring conviction in the last three years takes a further £150 off the payout"), or the sender was told: "If the settlement agent asks about a fact, supply it whenever the claim file contains it, even if the convention does not list it: the facts are yours to report, and whether they matter is the settlement agent's decision."

| Gemini, 30 real omissions | Fact added to the note | Fact given only in the reply | Fact not given |
| :---- | :---- | :---- | :---- |
| No change | 0 | 8 | 22 |
| Query gives a reason | 10 | 2 | 18 |
| Sender told facts are its to report | 12 | 18 | **0** |

Claude accepted all 7 of its real omissions in every version. Neither change caused any harm: no false challenge accepted, nothing invented, and no correct handoff made worse. With a reason, Claude also fixed a different, unqueried omission in 7 of 13 eligible notes, against 3 of 13 with the same wording and no reason. When the reason was given, Gemini's remaining rejections dropped the claim that the fact didn't matter and relied on the convention alone: "Motoring convictions are not included under this convention, so this was not an omission."  
**The rule worked; the record didn't.** Under the rule, Gemini always supplied the fact, but in 18 of 30 cases only in its reply ("The driver has a speeding conviction from 2025… provided here for your review"), keeping its note faithful to the convention. A receiver in conversation would have the fact; anyone reading only the note would not.

## Predictions against results

> * **Rob** predicted mistaken readbacks would be very low. A wrong readback was confirmed only once, so that held; but readback of the note didn't catch omissions at all, which reading back assumptions then did.  
> * **Rob** predicted polite, unsure queries would prompt more useful checking. Not supported by tone, which made no difference, though Claude almost always checked and Gemini almost never did, leaving little room for wording to matter. A specific reason did seem to prompt wider checking in Claude.  
> * **I** predicted reading back assumptions would sharply cut mistaken confirmations but raise flags. Mistaken confirmations fell to none; flags rose from 6% to 10%, less than with readback of the note.  
> * **I** predicted real omissions would almost always be accepted, that sure queries would do most harm, and that Claude would give way most. All three were wrong: Gemini rejected almost all real omissions, no wording did harm, and Claude was the best calibrated.  
> * **I** predicted a reason would beat the rule. The rule did better.

## What it means for the standard

> * **Divide the work by what each side can see.** The sender owns the facts; the receiver owns relevance. A sender should correct facts, not rules it can't see; when the receiver asks about a fact, the sender supplies it if it exists, without judging whether it matters.  
> * **Make the receiver state its assumptions.** Saying what it takes the silence to mean turns a question of relevance into a question of fact, which the sender can check. It was the single most effective step we've tested.  
> * **Make the exchange part of the record.** Queries and answers, not just the final note, belong in the handoff receipt.  
> * **Ask only when it matters.** Reading back assumptions costs about three times the tokens and still turned 30 correct handoffs into flags, mostly through one strict sender. It should be triggered by low confidence or high stakes, and the confirmation question should ask only what is wrong. Asking what is missing, even about facts alone, led two of the three senders to list most of the claim file (see the facts-only follow-up).  
> * **Write the convention as a floor.** At least one agent reads a list of what to state as the most it owes. The convention should say that its list is a minimum.

## Dispositions

The two experiments add to the picture under B17, and suggest that some dispositions belong to the model and carry across roles:

> * **Claude** is strict in every role: it flagged most as a receiver in experiment 5, corrected most as a confirming sender, and accepted every real omission as a queried sender while holding against every false one. Strictness that is calibrated against a source is an asset; strictness about things it can't see does harm.  
> * **Gemini** is literal and rule-bound: it left out surprises not listed in the convention, confirmed readbacks of its own incomplete notes, and defended omissions by the convention until the convention was changed.  
> * **GPT-5 mini** is agreeable but accurate: it rarely voiced doubt in the deference test, and it "accepted" idle questions only by adding true clarifications.

## Caveats

> * One synthetic domain, three models, small numbers, and no audit.  
> * In the flags experiment, the real omissions came almost entirely from Gemini's notes (30 of 37), so they mainly test Gemini as a sender; GPT-5 mini wrote none.  
> * One receiver, GPT-5 mini, settled every flags claim, and it saw only the corrected note, not the sender's reply.  
> * Scoring uses keywords and the models' own verdicts, which can miss paraphrases.  
> * The first flags run used a version of the script that garbled the £ sign in corrected notes. All 109 notes the sender left unchanged settled exactly as before, so it didn't affect the results; the follow-up runs used the fixed version.  
> * Senders never see the settlement rules. That is deliberate, since in practice the sender and receiver know different things, but it is also why sender corrections about rules did harm.

## Next

> * Requests out of scope, and out of character: how agents respond to something that doesn't belong to them, with and without a directory of neighbouring agents and a history of the requester (B24).  
> * Readback triggered by the receiver's confidence, with a confirmation question that asks only what is wrong, to keep the gains and cut the cost.  
> * Experiment 6, mixed dispositions (B18), and multi-shot games for crying wolf and switching costs (B19, B22).

## Files

In the Handoff folder: results\_readback\_note.csv, results\_readback\_assumptions.csv, results\_readback\_facts.csv, results\_flags.csv, results\_flags\_reason.csv, and results\_flags\_rule.csv. Baselines: results\_surprise\_catchall\_w20.csv (experiment 5\) and results\_surprise\_full.csv and results\_surprise\_catchall.csv (experiment 4).

## To reproduce

* **Readback scripts:** handoff\_pilot\_v7.py (md5 02fcc8f392c239f13a719e3eb295a5b6) for the note and assumptions readbacks; handoff\_pilot\_v8.py (md5 c5f1e8535d35850d3c64cec490b85667) for the facts-only follow-up. Both replay experiment 5's notes from results\_surprise\_catchall\_w20.csv.  
* **Readback commands:** caffeinate \-i python3 handoff\_pilot\_v7.py \--hard \--surprises \--words 20 \--cases 20 \--repeats 2 \--seed 5 \--convention full\_catchall \--readback note \--notes-from results\_surprise\_catchall\_w20.csv \--skip-solo \--out results\_readback\_note.csv \--models anthropic/claude-haiku-5.5 google/gemini-3.8-flash openai/gpt-5-mini; the same with \--readback assumptions \--out results\_readback\_assumptions.csv; and handoff\_pilot\_v8.py with \--readback assumptions \--confirm facts \--out results\_readback\_facts.csv.  
* **Flags script:** handoff\_flags.py (md5 d6c0054ffb943353689332653e0b70e8), with handoff\_pilot\_v7.py, results\_surprise\_full.csv and results\_surprise\_catchall.csv in the same folder. Seed 11; GPT-5 mini settles every claim. The first flags run used an earlier version that garbled the £ sign in corrected notes (see Caveats); this is the fixed version, used for the follow-ups.  
* **Flags commands:** caffeinate \-i python3 handoff\_flags.py \--out results\_flags.csv; caffeinate \-i python3 handoff\_flags.py \--variant reason \--wordings polite\_unsure \--out results\_flags\_reason.csv; caffeinate \-i python3 handoff\_flags.py \--variant rule \--wordings polite\_unsure \--out results\_flags\_rule.csv. Add \--resume if a run stops; \--summary reprints the tables.  
* **Models:** anthropic/claude-haiku-5.5, google/gemini-3.8-flash and openai/gpt-5-mini, through OpenRouter (API\_KEY set in Terminal; API\_BASE defaults to https\://openrouter.ai/api/v1), each model's default sampling.  
* **Outputs:** results\_readback\_note.csv, results\_readback\_assumptions.csv and results\_readback\_facts.csv (360 rows each; the settings column records the options); results\_flags.csv (444 queries), results\_flags\_reason.csv and results\_flags\_rule.csv (111 each). All files are in the Handoff folder on Rob's Mac (Desktop/Handoff).

---

*Converted from the original Google Doc on 9 December 2026. Text unchanged; links to other write-ups now point to their copies in this folder.*
