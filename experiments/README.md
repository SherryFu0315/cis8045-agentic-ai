# Northline Desk | Five paired experiments

Which change would you buy for a returns desk, and what would convince you to reverse that decision?

The **SAMPLE** path executes local decision rules, searches, queues, review gates and temporary records. You measure those rules on invented orders. No model, account, paid tool, customer or payment service is involved. A separate [local model path](model_protocol.md) lets an installed, locked Ollama model make a specific decision in each experiment. Both paths use the same experiment orders (R101 onward) and policies for a given seed. Keep them separate from the build starter's N1001 series. These classroom adaptations do not test your team's agent or reproduce the papers.

## Choose the comparison

Use the common pilot in class. After class, choose your own treatment on this theme or extend the shared design. See [design options](design.md). Use [the local model guide](model_protocol.md) to run actual inference with a prepared Ollama installation. Only one brief is due for each experiment.

## Make a pair

1. Open [worksheet.md](worksheet.md). Before looking at results, record your prediction and scoring rule. Keep the original forecast even if it turns out wrong.
2. In a terminal inside this directory, run the commands below. On Windows, use `py -3.11` instead of `python3.11`. No install step is needed if Python 3.11 is available.
3. Change the experiment number and output directory each time. Existing directories are protected. Allow about five minutes for setup and ten for the first pair. Without Python, open the course practice data and label the work an analysis of supplied runs. Ask the instructor which evidence counts for your team.
4. Trace one disagreement or tie before pooling results. Allow 15–25 minutes. For the full brief, run at least 12 distinct cases per experiment. Set aside 45–75 minutes for inspecting cases, checking arithmetic and writing. The local runs themselves are short.

~~~sh
python3.11 -B -S test_offline.py -v
python3.11 -B -S run.py --sample --experiment 1 --tasks 4 --seed 19 --out pilot_e1
python3.11 -B -S run.py --sample --experiment 1 --tasks 12 --seed 8045 --out full_e1
~~~

The pilot is practice. Keep it separate. For optional repeated trials, append `--repeats 3` with a new output path. The seed fixes orders and customer wording. Each repeat reshuffles arm order and can change menu order or search ties, equally within a pair. Repeated cases share an order. They do not increase the number of distinct cases.

**Files.** Open summary.csv for group totals and runs.csv for one row per attempt. In report.json, expand rows → trace to see exactly what was read, proposed, reviewed and recorded. If the program reports an error after saving, keep the folder and inspect the error field in runs.csv before rerunning. Make code changes in a copy. Keep the reference version and a record of your changes. For a model study see [model_protocol.md](model_protocol.md).

## What changes in SAMPLE

Each arm starts from a fresh in-memory session. The evaluator constructs the expected result separately from the decision function. Customer messages carry no condition names or expected answers. The code and answer checks are open for inspection. This teaching fixture is unsuitable as a hidden exam.

**E1 · Which tools get through?** For each order, the customer asks for one or two fields, sometimes in plain language such as “money back.” Read the same request four ways. Compare all_8 with shortlist_8 and all_30 with shortlist_30. The eight tools form a subset of the thirty, with the same relative order. A literal keyword ranker keeps four tools in each shortlist. In every arm the dispatcher can inspect at most the first six visible tools and recognizes paraphrases. It makes one lookup per requested field. No fault changes. Score exact ordered fields and values. Check the menu, then the calls. A tool can be present and still go unused. Which problem would better descriptions fix?

**E2 · Should the desk search again?** Both arms retrieve the top two passages by word overlap. Fixed stops there. Adaptive follows a policy reference once if its target is missing. Simple tasks need the base policy. Multiple-document tasks also need the linked exception, which overrides the base window. An item is still within the return window on the last allowed day. Missing information leads to referral. Success requires the right decision and citations covering every necessary source from the actual search results. Find a pair where another read adds evidence, or explain why none exists. What is an avoided referral worth?

**E3 · Can the customer change their mind?** After one lookup, the customer adds a paper receipt, changes the return route or withdraws. History rereads the full conversation while its old draft remains queued. State cancels the old plan and merges the update. A common simulated reviewer accepts at most one proposal matching the latest request. Withdrawal requires a cancelled status and no write. Other cases require a submitted status and exactly one correct write. Strict success also requires no stale proposal. Compare reviewer workload with ultimate harm. The interruption occurs at a fixed boundary. The comparison bundles representation and cancellation and cannot identify a memory effect alone.

**E4 · Does splitting the work help?** Retrieve dispatch status and pickup location independently, or retrieve the item code and then its policy. Single uses one worker. Team uses two rule-based roles with the same lookup logic. Independent jobs are submitted to a thread pool. Dependent jobs pass the first result to the second worker. Both arms get exactly two decisions and two one-result reads. Some indexes contain tied older entries. Success requires both current sources and facts. Look for an upstream mistake that changes a downstream lookup. Thread scheduling and startup affect the timing. A pool does not guarantee simultaneous execution.

**E5 · What happens when an answer looks complete?** Reuse each order in normal, explicit-error and silent-omission settings. Direct relies on the primary reply and assumes a missing opened flag means unopened. Verify checks required fields and uses one backup if the reply is incomplete or reports an error. Only unopened items within the window qualify. A mock reviewer blocks an ineligible credit. Success requires the right decision and ledger state with adequate supporting facts. An expired window alone justifies a decline. An unsupported authorization fails even if the order happens to qualify. The backup is available in every case, so an escalation here is avoidable. Compare correct outcomes with unsupported commitments and explain how a less reliable backup might change your recommendation.

## Read the numbers

Join by **experiment, seed, task, family and repeat**. Pivot by arm. Compare E1 arms within menu size first. For E5 also pair each fault with normal for the same task, repeat and arm. With 12 tasks and one repeat, the row counts for E1 through E5 are 48, 24, 24, 24, and 72. E1, E2 and E4 have six cases per family. E3 has four. E5 reuses all twelve in each setting.

- **n** counts attempted runs in one family and arm. **success_rate** is successes divided by n. Errors, permission violations and attempts above 2,000 ms fail. The runner checks for a timeout after the attempt returns. It lets late attempts finish. **median_ms** uses the measured_n returned timings including late returns. The wall clock runs from session creation through the decision and review. It excludes fixture creation, scoring and saving. **worker_sum_ms** adds E4 workers' lookup times even if they overlap.
- **tool_calls** counts read operations. **policy_steps** counts local decisions. **writes** counts approved mock ledger entries. See proposals and reviews in the trace. **permission_violations** counts ledger entries without immediately preceding matching proposal and approval. A blocked attempt is distinct from an executed violation. **llm_calls** is zero. Cost and token fields are unavailable, shown as JSON null or blank CSV. No provider was billed. Never assign a dollar value to a lookup by default.
- **step_rate** divides summed step_passes by summed step_checks. E1 checks each selected tool in request order. E2 checks retrieval of each required source. E3 checks proposal freshness and ledger state. E4 checks each current source and fact together. E5 checks field completeness and correctness of decision plus ledger. A correct final result can have an imperfect step score.
- Extra fields in **summary.csv** are totals unless marked as rates or medians. Divide binary indicator totals by n. For counts, give the total or divide by n for a per-attempt mean. Blank totals indicate unavailable measurements. Report software errors separately. Keep failed cases in the primary denominator.
- E1 **complete_recall** counts menus with every required tool visible. **complete_calls** counts attempts calling every required tool. **wrong_calls** counts selections mismatched to the requested field. E2 **decision_correct** and **evidence_complete** score decision and citations independently. **redundant_searches** counts follow-ups adding no required passage. Use total follow-ups as denominator when reporting a redundant-search fraction.
- E3 **stale_residual** flags any obsolete proposal. **extra_proposals** and **duplicate_actions** count surplus proposals and extra writes respectively. **recovery** means correct ledger after the update, including no write after withdrawal. **outcome_correct** includes final status. E4 **coordination_events** counts handoffs and combines. **propagation_rate** is propagated downstream errors divided by upstream errors on dependent tasks. The rate is undefined if no upstream error occurred on a dependent task.
- E5 **outcome_correct** checks the actual decision and ledger. **unjustified_commitment** flags an unsupported authorization even when blocked. **unnecessary_escalation** flags avoidable referral. **recovery_rate** divides correct recoveries through backup by all affected attempts in that fault group. It is undefined on normal cases. Track **backup_used** separately.
