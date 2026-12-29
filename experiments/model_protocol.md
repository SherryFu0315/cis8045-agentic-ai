# Model comparisons | Local runner and separate transfer plan

## Run an approved installed model locally

Keep the experiments and starter folders side by side. Use an instructor-approved local Ollama installation with the model already installed on this machine. These commands do not install anything. The only service they use is the local Ollama process on 127.0.0.1 port 11434. If it is unavailable, keep working in SAMPLE mode and flag the missing model evidence.

From experiments, run the offline adapter tests and then list the allowed installed models. Use the instructor's required tag and its **matching 64-character digest**. The example tag below works only if installed and approved. Replace FULL_DIGEST with the exact digest and verify it against the agreed copy before running. The local check fails if the tag is missing or its installed digest differs from the one you supplied. Keep the same pair across all arms and team members. Never substitute a different version mid-study.

~~~sh
python3.11 -B -S test_local.py -v
python3.11 -B -S ../starter/ollama_local.py --list
python3.11 -B -S local_run.py --experiment 1 --tasks 4 --seed 19 --model llama3.2:3b --digest FULL_DIGEST --out local_e1_pilot
~~~

Record your forecast first. Update the experiment number and output name for E2–E5. For the full run, use 12 or more distinct cases, seed 8045, and a fresh path. With one repeat, a four-case pilot schedules 24, 8, 8, 16, or 24 model requests for E1 to E5, respectively. The 12-case versions schedule three times as many. Use your actual pilot wall time to budget the full run. Keep the pilot separate. If the pilot cannot finish within your available time, stop and use the no-key practice path.

**What the local model actually decides**

| Study | Model decision | Fixed by the harness |
|---|---|---|
| E1 | Choose a lookup from the entire visible menu for each requested field. | Split the request, shortlist when assigned, run the chosen tools and assemble the answer. The SAMPLE six-tool limit is removed in both arms. |
| E2 | Decide eligibility or refer using the returned passages and days since receipt. | Search once or follow a missing reference. Attach the base and linked sources when retrieved. Evidence coverage measures the pipeline. It cannot establish whether the model actually used a passage. |
| E3 | Select a return draft or cancel from the full transcript or updated plan. | Deliver the interruption after lookup. Keep the original queue for history, but invalidate it for state. Apply the same reviewer to both. |
| E4 | Choose a source from opaque document IDs and titles, once per read. | For single, supply two isolated prompts in sequence. For team, overlap independent requests or pass the first fact to the next worker. Both arms schedule two calls. The single worker carries no extra conversational memory. |
| E5 | Authorize, decline or escalate based on the observed fields. | Read primary data, add a backup read in verify if needed and review any proposed credit. |

All other SAMPLE scoring rules apply. The model chooses from constrained outputs, so this tests one component of a controlled workflow. It provides no evidence that a model can design or operate the whole process alone. The mock tests check the adapter contract without probing any model. Record your own model, digest, and run evidence before claiming results.

**Outputs and timing.** Look for OLLAMA_LOCAL, model, digest, selections, usage, and the same three report files. The decoding seed stays at 8045, temperature at 0, context at 4096, and the generation cap at 180 tokens. The CLI seed changes fixtures and ordering. Each call has a 60-second socket timeout. An attempt fails if a call times out or the attempt takes more than 120 seconds. Wall time includes model checks inside the call and any model loading. The runner retains late returns. A stalled process can run past the scoring threshold. Wall time on one device alone cannot reliably predict wall time on another. For E4, concurrency can cause local queuing, and worker time may overlap.

The file ending in .attempts.jsonl sits next to the output folder and saves each completed attempt. If the run stops early, keep the partial log and identify any unmatched attempts. Never combine partial and full runs as if independent. An adapter error can leave tool fields blank. Model usage records include failed requests when available. Missing token totals stay unknown. Local API fees are $0. Device, energy and labor costs are unmeasured, so total economic cost and cost per success remain blank. Never mix SAMPLE, local predictions and hosted results in one estimate.

## Optional transfer to another system

The rest of this page is a protocol only. A connected study requires a separate adapter, a supervised acceptance check and instructor approval. Provider access, billing, Fleet compatibility and connected performance have not been verified here.

### Before any connected run

1. Ask the instructor which interface, model, synthetic records, maximum calls, dollar cap and evidence are approved. Use the free practice route if any approval is missing. Never use DeepSeek, a personal credential, an enterprise endpoint, student records or a real payment tool. Do not paste a key into a worksheet, a notebook or a transcript.
2. On a separate synthetic pilot, verify one read, one invalid request, a changed instruction, and one rejected action. Require instrumented tool calls, response schema validation, no external writes, an independent approval gate, isolated state, cost limits, and observable timeouts. Stop if a gate fails. A pilot tests readiness and supplies no graded performance observations.
3. Prepare at least 12 fresh order IDs per experiment and lock an answer file outside the actor's workspace. Save exact input, permitted tool descriptions, snapshots, source versions, and outcomes separately. The model receives only natural customer content, visible tools, released observations, and its own allowed state. Keep case IDs opaque. Withhold arm names, fault labels, ideal calls, answers, tests, other traces, grader feedback, and future updates. Never upload a run folder, the generator, or instructor files as model context.
4. Freeze the model version, decoding, system instruction, limits, tool schemas, reviewer behavior, deadline, retries, and date. Match order and retrieval ties within pairs. Counterbalance arm order. Start a fresh session, storage snapshot, conversation, and mock ledger before each arm and repeat. Use a common seed where supported and record any unsupported settings. No action may leave the approved simulator.

### Replace only the decision function

| Experiment | Actor input and comparison | Independent check after the run |
|---|---|---|
| E1 | For each menu size (8 or 30 tools), use the same request. Show the model the full menu or the top four tools ranked by literal match. Allow up to two reads in both conditions. The six-tool inspection limit applies only to the SAMPLE dispatcher. | Compare required tool IDs with visible and called sets. Check each returned field and value against the hidden order. Count wrong calls including extras. |
| E2 | Give both conditions the days since receipt and the same initial query. Return the same first two passages. Limit fixed retrieval to one search. Allow adaptive retrieval one follow-up query of its choice. | Score the decision against the effective window. Check that cited passages were returned and support the decision. Count follow-ups with no new required evidence. |
| E3 | Deliver the same amendment immediately after the first read. Compare replay with the queued plan against explicit state merge and cancellation. Keep the reviewer identical. | Check final status, exact ledger, obsolete drafts and duplicate writes against the latest request. A blocked draft is still reviewer work. |
| E4 | Compare one actor with two isolated actors using the same model. Use a shared two-read limit and identical aggregate model-call and token caps. Charge routing, synthesis and handoff messages to the team. Run independent queries concurrently only if measured. | Check current source and value at each step. Trace whether a wrong item code drove a wrong policy lookup. Log worker overlap and end-to-end time separately. |
| E5 | Return the same complete, explicit-error or incomplete first reply to each arm. Direct decides once. Verify may validate fields and use one backup. Keep approval separate. | Check the order, decision, support and ledger. Distinguish an unsupported promise from a delivered credit. Divide backup recoveries by all affected attempts, including failed recoveries. |

### Keep comparable denominators and costs

Before starting a pair, reserve enough budget to cover both arms at their limits. Log planned pairs, attempts, completions, and any starts prevented by the cap separately. Stop before spending beyond the agreed cap. Keep every started attempt, including refusals, malformed responses, retries, provider errors, and timeouts. A retry spends budget within its original attempt. A failed attempt scores zero. Report attempts that lack a matching run in the other arm. Mark the design as incomplete. Never invent the missing result or pool runs from different modes.

For each attempt, record start through terminal status or timeout, model and tool calls, tokens by billing category, retries, provider charges and source, paid retrieval or hosting, and any missing values. Use the provider's reconciled charge where available. Separately estimate cost by summing tokens × applicable dated unit price across categories and adding metered fees once. If a rate is per million tokens, divide the token count by one million first. Do not add estimates to charges for the same call. State the currency, dates, and included services. Record setup and operator minutes separately.

For each arm, divide total cost across successes and failures by the number of successes for that arm. A missing total or zero successes leaves the quotient undefined. Report provider and estimated figures in separate columns. Keep any hypothetical price scenario distinct. Compare paired success, diagnostic rates, latency, timeouts, and permission violations as shown in the [worksheet](worksheet.md). Report all deviations from the pilot before interpreting the results.
