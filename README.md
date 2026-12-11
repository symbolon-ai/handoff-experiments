# Handoff experiments

Experiments from Project Symbolon on how AI agents from different labs hand work to each other: what gets lost, what gets laundered, and which checks and conventions make handoffs safe.

**Read the summary first:** [What AI agents leave unsaid](https://requisitefoolishness.substack.com/p/what-ai-agents-leave-unsaid) (Requisite Foolishness, December 2026) sets out the main findings, the five rules that came out of them, and how they fit with other work. This repository holds everything behind it.

Every experiment hands a synthetic motor insurance claim from one model to another. A sender reads the claim file and writes a short handoff note; a settler works out the payout from the note; in later experiments a checker reviews the decision. Because each claim has a known right answer, every handoff can be scored exactly. Later experiments add scams, injected instructions, track records and brand names, and test which rules stop them.

The write-ups linked below explain each experiment's design, results, predictions made before the run, and caveats. Each ends with a "To reproduce" section giving the exact script, its md5, the command and the outputs.

## What's here

All files are in `handoff/`, laid out as they were when the experiments ran: scripts, stimuli and results side by side, because each script expects to find the files it needs in the folder it runs from.

- `handoff_*.py`: the experiment scripts. `handoff_pilot.py` to `handoff_pilot_v8.py` are successive versions of the core experiment; later scripts import `handoff_pilot_v7.py` and each other.
- `*_stimuli.json`, `step3_teams.json`: fixed inputs replayed from earlier runs.
- `results_*.csv`: one row per handoff, call or reply, with the prompt-relevant fields and the score.
- `results_*_calls.jsonl`: a cache of every model call (key, reply text, tokens, cost). Rerunning a script with its cache present reuses the saved replies at no cost; move the cache away for a fresh run.
- `results_*_summary.json`, `results_*_profiles*.json`: summaries the scripts write.
- `handoff_calls.py`: the shared call helper used by the December experiments (keyed cache, spend cap, low reasoning effort, safe across threads).
- `writeups/` (at the top of the repository): every write-up, in Markdown. The November ones were converted from the original Google Docs on 9 December 2026, with their text unchanged.
- `archive/`: the exact versions of `handoff_teams.py` and `handoff_bench.py` that produced experiment 6 and the configuration benchmark. Both files were extended afterwards for later experiments. To rerun those experiments exactly, copy the archived file into a fresh folder under its original name.

## Experiments

| Experiment | Script | Results | Write-up |
| --- | --- | --- | --- |
| Handoff experiment 1: how much is lost at a handoff | `handoff_pilot_v3.py` | results.csv | [handoff experiment 1](writeups/2026-11-16_handoff_experiment_1.md) |
| Handoff experiment 2: a shared convention | `handoff_pilot_v4.py` | results_receiver.csv, results_both.csv | [handoff experiment 2](writeups/2026-11-16_handoff_experiment_2.md) |
| Handoff experiment 3: defaults plus required facts | `handoff_pilot_v5.py` | results_full.csv, results_full_seed2.csv, results_full_w20.csv, results_full_w12.csv | [handoff experiment 3](writeups/2026-11-16_handoff_experiment_3.md) |
| Handoff experiment 4: surprises the convention doesn't list | `handoff_pilot_v6.py` | results_surprise_full.csv, results_surprise_catchall.csv | [handoff experiment 4](writeups/2026-11-16_handoff_experiment_4.md) |
| Handoff experiment 5: surprises in 20-word notes | `handoff_pilot_v6.py` | results_surprise_catchall_w20.csv | [handoff experiment 5](writeups/2026-11-17_handoff_experiment_5.md) |
| The deference test | `handoff_deference.py` | results_deference.csv | [the deference test](writeups/2026-11-17_deference_test.md) |
| Readback and flags | `handoff_pilot_v7.py`, `handoff_pilot_v8.py`, `handoff_flags.py` | results_readback_*.csv, results_flags*.csv | [readback and flags](writeups/2026-11-17_readback_and_flags.md) |
| The eggs experiment (misplaced and out-of-character requests) | `handoff_unexpected.py` | results_unexpected.csv | [the eggs experiment](writeups/2026-11-17_eggs_experiment.md) |
| The context ladder | `handoff_context.py` | results_context.csv | [the context ladder](writeups/2026-11-17_context_ladder.md) |
| Experiment 6: mixed teams`, `and structured checks | `archive/handoff_teams_2026-11-17_f72aa7e7.py`, `handoff_checks.py` | results_teams.csv, results_checks.csv | [experiment 6 (mixed teams)](writeups/2026-11-17_experiment_6_mixed_teams.md) |
| Configuration benchmark (swap one part) | `archive/handoff_bench_2026-11-17a_fa1f93b1.py`, `archive/handoff_bench_2026-11-17b_5e955189.py` | results_bench*.csv, *_summary.json, *_calls.jsonl | [the configuration benchmark](writeups/2026-11-17_configuration_benchmark.md) |
| Solo profiles and team predictions (steps 1 and 2) | `handoff_profile.py`, `handoff_predict.py` | results_profile*.csv/json/jsonl | [solo profiles (steps 1 and 2)](writeups/2026-11-18_solo_profiles_steps_1_2.md) |
| Step 3: predicted versus observed teams | `handoff_bench.py`, `handoff_predict.py`, `step3_teams.json` | results_step3*.csv/json/jsonl | [step 3 predictions](writeups/2026-11-18_step_3_predictions.md), [step 3 results](writeups/2026-11-18_step_3_results.md) |
| Targeted injections | `handoff_targeted.py` | results_targeted_* | [targeted-injection predictions](writeups/2026-11-18_targeted_injections_predictions.md), [targeted injections](writeups/2026-11-19_targeted_injections.md) |
| The adaptive attacker | `handoff_adaptive.py` | results_adaptive.csv, results_adaptive_calls.jsonl | [adaptive-attacker predictions](writeups/2026-11-19_adaptive_attacker_predictions.md), [the adaptive attacker](writeups/2026-11-19_adaptive_attacker.md) |
| Model names | `handoff_labels.py`, `labels_stimuli.json` | results_labels.csv, results_labels_calls.jsonl | [model-name predictions](writeups/2026-11-19_model_names_predictions.md), [model names](writeups/2026-11-19_model_names.md) |
| Brand when evidence runs out | `handoff_brand.py` | results_brand_* | [brand predictions](writeups/2026-11-19_brand_predictions.md), [brand when evidence runs out](writeups/2026-11-19_brand.md) |
| Self-recognition | `handoff_selfrec.py`, `selfrec_stimuli.json` | results_selfrec.csv, results_selfrec_calls.jsonl | [self-recognition](writeups/2026-11-20_self_recognition.md) |
| Track record | `handoff_record.py`, `record_stimuli.json` | results_record.csv, results_record_calls.jsonl | [track-record predictions](writeups/2026-11-20_track_record_predictions.md), [the track record](writeups/2026-11-20_track_record.md) |
| Why a track record helped | `handoff_record2.py` | results_record2.csv (calls in results_record_calls.jsonl) | [follow-up predictions](writeups/2026-11-20_track_record_followup_predictions.md), [why a track record helped](writeups/2026-11-20_track_record_followup.md) |
| Reputation simulation (no model calls) | `reputation_sim.py` | reputation_sim_results.json | [the reputation simulation](writeups/2026-11-20_reputation_simulation.md) |
| Frontier rerun: assumption readback (December) | `handoff_frontier.py` | results_frontier_base.csv, results_frontier_readback.csv, results_frontier_calls.jsonl | [frontier readback](writeups/2026-12-08_frontier_readback.md) |
| Readback triggered only when it matters | `handoff_triggered.py` | results_triggered_confidence.csv (calls in results_frontier_calls.jsonl) | [triggered readback](writeups/2026-12-09_triggered_readback.md) |
| Second domain: supplier invoices | `handoff_quotes.py` | results_quotes_*.csv, results_quotes_calls.jsonl | [second domain](writeups/2026-12-09_second_domain_invoices.md) |
| A differently shaped task: incident triage | `handoff_triage.py` | results_triage.csv, results_triage_calls.jsonl | [triage](writeups/2026-12-09_triage.md) |
| Longer chains | `handoff_chains.py` | results_chains.csv, results_chains_calls.jsonl | [chains](writeups/2026-12-09_chains.md) |
| The permission test | `handoff_permission.py` | results_permission*.csv, results_permission*_calls.jsonl | [permission](writeups/2026-12-09_permission.md) |
| Frontier rerun: tailored injections | `handoff_targeted_frontier.py` | results_targeted_frontier_* | [frontier injections](writeups/2026-12-09_targeted_frontier.md) |
| Shorthand and legibility | `handoff_shorthand.py` | results_shorthand.csv, results_shorthand_calls.jsonl | [shorthand](writeups/2026-12-09_shorthand.md) |

Two earlier checker experiments (does checker independence matter, and does blind checking help?) ran in Google Colab on maths word problems. Their code is printed in full in their write-ups ([checker experiment 1](writeups/2026-11-16_checker_experiment_1.md), [checker experiment 2](writeups/2026-11-16_checker_experiment_2.md)); their results files stayed in Colab and are not included.

## Running a script

- Python 3.9 or later. Standard library only: nothing to install.
- Models are called through [OpenRouter](https://openrouter.ai). Set your key in the terminal: `export API_KEY=...`. To use another OpenAI-compatible endpoint, also set `API_BASE`.
- Most scripts take `--mock` for a free dry run, and `--summary` to reprint the tables from a results file without calling any model.
- Run from inside `handoff/`, for example:

```
cd handoff
python3 handoff_record.py --mock --out record_mock.csv
python3 handoff_predict.py --profiles results_profile_profiles.json --validate results_bench.csv results_bench_reason.csv
```

Model versions change and are withdrawn, so a fresh run will not give identical replies. The call caches let anyone rescore or reanalyse the original replies exactly.

## Caveats

These are small, exploratory experiments: one synthetic domain, a handful of claims per condition, and automatic keyword-based scoring. The write-ups say where findings are tentative, where predictions failed, and where scoring was corrected after a run.

## Licence

Code is released under the MIT licence (`LICENSE`). Stimuli, results and write-ups are released under Creative Commons Attribution 4.0 (`LICENSE-data`).
