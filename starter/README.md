# Northline Desk · CIS 8045

A customer wants to return a $42 reading lamp. You have the order history and two versions of the policy. Which one applies? What can the desk do before a supervisor approves the request?

Northline is fictional. Everything in this folder’s **core lab** runs with Python 3.11 and its standard library. The components under `optional/` have separate dependencies. No login, cloud model, paid key, real customer, purchase, message or refund is involved in this lab.

For the recommended January 4 Ollama path start with [the editable loop](WORKSHOP.md). The [compatible client](COMPATIBLE.md) uses a second interface. The [framework guide](optional/README.md) covers LangChain, LangGraph and Gradio. The steps below work without a language model.

## Start in five minutes

Extract the entire starter folder. In Terminal or PowerShell, change into it. On Windows with the Python launcher, replace `python3.11` with `py -3.11`. Use a school machine prepared by the instructor if your device cannot start a local server. The flags `-B -S` prevent Python from writing bytecode and skip automatic site initialization. If you have a browser only, pair with someone who can launch the lab and take the controls on that machine.

```sh
python3.11 -B -S test_starter.py
python3.11 -B -S app.py --sample --trained --day 1
```

Open [the desk](http://127.0.0.1:8045/) in your browser. Keep the terminal open. If the port is already taken, add `--port 8046` and use that port in the URL. Stop the server with Ctrl+C before restarting. No installation is needed. If your managed device blocks loopback, use the command-line exercise below. The last automated test needs loopback. The rest run with `python3.11 -B -S test_starter.py Core`.

**What chooses the next tool?** With `--trained`, a small softmax classifier learns to choose the next tool from seven synthetic demonstrations when Python imports [trained.py](trained.py). It sees the intent, observation flags and preview permission. Code binds the arguments and checks each call. The classifier never reads free-form English or approves a change. Omitting `--trained` runs a scripted policy for comparison and troubleshooting. Both use deterministic synthetic tools. This exercise shows tool orchestration. It cannot establish how well an LLM handles real customer requests.

## January 4 · Build the first decision

Allow about 35 minutes after launch. Choose a path. Work in pairs and switch operator and observer roles halfway through.

**Browser path, 15 minutes.** Use the supplied switch and method selector to build a desk that can read policy but initially cannot preview a return.

1. Uncheck **Allow eligibility preview**. Run **Status N1001**. Open the first trace entry and identify the field that answers the request. The desk should stop after one lookup.
2. Run **Return N1001**. Open the second trace entry. Record the active source and exact passage. Explain why the desk stopped at `read_only`.
3. Enable preview and choose **Store credit**. Run the same return. Find the new call, its two arguments and the amount in cents. The result is a draft. Verify that the ledger is empty and that there is no approval button.
4. Use **Save trace JSON** before running the next request. The file includes the starting configuration, tool observations, outcome and session ledger. It omits the review token. Only use classroom fixtures.

**Python path, 15 minutes.** Copy [build.py](build.py) to `my_desk.py`. Run `python3.11 -B -S my_desk.py`. Change `ALLOW_PREVIEW` to `True` and `METHOD` to `"store_credit"`. Run it again. Trace the change in the calls for N1001. Read `next_call`. Extend the source check to require `passage["category"] == state["observations"]["lookup_order"]["category"]` before a preview. Keep the gate in [desk.py](desk.py) intact. Try N1003 and explain how the category changes the passage. To see the reference result for a single request, run the command below.

```sh
python3.11 -B -S demo.py --sample --trained --day 1 --request "Return N1001" --method store_credit
```

**Both paths, 20 minutes.** Run the acceptance cases below. Tell your partner which decision belongs to the planner and which rule the retailer enforces regardless of the planner. Explain why copying the retired 60-day rule from STD-v1 would change N1002. Pick one decision at a target company. Sketch its equivalent order record, policy source and prohibited action with invented examples. Use these notes for the team canvas.

| Synthetic request | Check before moving on |
| --- | --- |
| Status N1001 | Delivered. One read. |
| Return N9999 | Clarify. No invented order. |
| Return N1001 | Day 14. STD-v2. 4200 cents. Draft on Jan 4, pending review on Jan 11. |
| Return N1002 | Day 45. Declined under STD-v2. |
| Return N1003 | Day 8. CLR-v1 makes clearance final sale. |
| Return N1004 | Day 30. STD-v2 includes the boundary. |
| Return N1005 | In transit. The preview checks SHIP-v1 and declines. |

These are public acceptance examples. Keep your later experiment cases separate and withhold their answer keys from the planner.

## January 11 · Put a reviewer in control

Restart the desk. The second mode adds a separate tool process and a human decision. Allow about 45 minutes.

```sh
python3.11 -B -S app.py --sample --trained --mcp
```

1. **Inspect the tool boundary, 10 minutes.** Confirm the header shows MCP over stdio. Expand **Tool contracts**. A local child process announces its three functions through Model Context Protocol (MCP). Find the required arguments. There is no write tool in that list. The order and passage are retrieved from read-only SQLite tables. Inspect [retail.py](retail.py) for the active-version and category filters. The tiny corpus currently contains just one active match per category. The ranking code alone tells us nothing about search quality at scale.
2. **Reject, 5 minutes.** Run Return N1001 with original payment and preview enabled. Read its total, method and source. Check the ledger before and after **Reject**. It stays empty. This is one person role-playing a supervisor on a local machine.
3. **Edit and review again, 10 minutes.** Run the return again. Click **Edit to store credit**. Inspect the fresh proposal and confirm zero writes. A new identifier invalidates the old review. **Approve** once. Find the recheck, the one ledger row for store credit, and the original request in the saved trace. Run N1001 again. Explain why the ledger still holds one row.
4. **Hand off, 10 minutes.** Have your partner run N1004 and reject it. The ledger retains the previous N1001 row. Distinguish the cumulative count from a new write. Save the trace before **Reset session**, which discards this session’s ledger and any pending request.
5. **Adapt, 10 minutes.** Draw your team’s states from first lookup to a draft, refusal or review. Name the one field a reviewer may edit, the operation that must run again and the record used to prevent a duplicate. Preserve the starting configuration and an acceptance trace for your January 17 freeze. The course syllabus specifies the actual submission.

If the browser is unavailable, use the same state transitions from a terminal. Enter `edit` followed by `approve` to review the changed method. Each new CLI process starts empty.

```sh
python3.11 -B -S demo.py --sample --trained --mcp --request "Return N1001" --interactive
```

For a scripted regression walkthrough, run `python3.11 -B -S demo.py --sample`. It prints one JSON object per line. The final three objects use scripted reviewer fixtures for rejection, edit and approval. A single `--request` never approves itself.

### Optional Fleet role-play

If an instructor has already authorized a Fleet workspace, one student can draft the tool choice there using just the three schemas and the synthetic request. Ask for one tool name and its arguments, then a pause. A second student runs the local request and reveals the matching observation from the trace, one at a time. Compare each proposed call with the local record and note any differences. A third student reviews the proposal only on the local desk. If Fleet is unavailable, exchange the same proposals on paper and run the local classifier. This manual replay never connects Fleet to your computer. Do not publish an endpoint, upload traces with tokens, provide credentials or call a live business system. Label any locally executed trace with its actual planner.

## How to connect your own code

[desk.py](desk.py) exposes a small interface. `ask` runs a full planning loop. For an external planner, use the three public methods below instead. A returned snapshot is a stop signal. The guard accepts up to six planning calls per request. The human gate remains separate.

```python
from desk import Desk
from trained import choose

with Desk(sample=True, transport="mcp", planner=choose) as desk:
    result = desk.start_request("Return N1001", method="original_payment")
    while result is None:
        state = desk.state_for_planner()  # independent copy
        result = desk.step(choose(state))  # {"name": ..., "args": {...}}
    print(result["status"], result["proposal"], desk.count())
    if result["status"] == "pending":
        decision = input("Type approve or reject, or leave blank to stop > ").strip()
        if decision in ("approve", "reject"):
            result = desk.review(decision, result["proposal_id"])
            print(result["status"], desk.ledger())
```

An edit uses `desk.review("edit", result["proposal_id"], "store_credit")` on an original-payment proposal. Use the **new** result for a fresh review. Never expose review identifiers to the planner. `state_for_planner()` contains the request, intent, order, requested method, preview setting, permitted tools and observations. A changed amount, wrong order, unsupported operation, reused review or missing tool stops the action.

**Local API.** [app.py](app.py) serves [index.html](index.html) and a same-origin JSON interface. Open `/` to create the in-memory browser session, then use `GET /api/state`. `POST /api/ask` takes `{"request":"Return N1001","method":"original_payment","preview":true}`. `POST /api/review` takes a decision and active proposal ID, plus the replacement method for edits only. `POST /api/reset` takes `{}`. All requests stay on 127.0.0.1. Cookies separate browser profiles, while tabs in one profile share one session. The server holds up to 12 sessions until stopped. This classroom process has no real user authentication or durable records. Keep it on one trusted machine.

**Transport.** [mcp_local.py](mcp_local.py) implements a small JSON-RPC stdio subset for this client and server, including initialization, discovery and tool calls. The child receives no application credentials. Each call has a four-second response timeout. The local pair has no hosted connector or interoperability certification.

**Reading the trace.** `tool_calls` counts top-level calls including review rechecks and the single successful ledger write. It excludes gates and internal SQL. `planner_turns` counts planner choices. `planning_wall_ms` ends at the first decision and excludes manual review and startup. The local scripted and classifier modes have zero billed dollars and zero LLM calls. They provide no estimate of hosted latency, accuracy, tokens or cost. Use the experiment protocol for formal measurements.
