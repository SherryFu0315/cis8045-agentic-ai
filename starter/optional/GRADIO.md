# Northline Desk with Gradio Blocks

Run these commands from `starter/optional` in the prepared Python 3.11 environment with the versions in [requirements.txt](requirements.txt). Keep the neighboring starter files together. If this environment is unavailable, use the [standard-library desk](../README.md).

```sh
python -B test_panel.py
python -B panel.py --sample
```

Open [the local panel](http://127.0.0.1:8046/) on the same computer. Here `--sample` uses the local trained tool classifier. There are no LLM calls. Keep the service private and stop it with Ctrl+C. Only enter synthetic classroom requests.

1. Pick **Jan 4** and run **Return N1001**. Find the passage and the $42 draft in the trace. Approval stays disabled. Reset before changing sessions.
2. Pick **Jan 11**. Run the same return. The LangChain tool calls use the local MCP process. LangGraph pauses at review. **Reject** leaves the ledger empty.
3. Run it again. **Edit** switches original payment to store credit. Read the revised proposal and check that the ledger remains empty. **Approve** records one internal request in SQLite. Try the same order again and check the count. The simulation never issues a refund.
4. Copy the decision and trace before starting another request. The ledger persists across requests in this session. Reset clears the ledger and any pending review. Refreshing the page or letting the session expire can lose your work.

## Optional local LLM

Use only an instructor-approved, already installed model on the same computer. Stop the classifier panel first. The first command lists eligible local tags and digests. Replace both placeholders in the second command with a matching pair.

```sh
python -B ../ollama_local.py --list
python -B panel.py --model TAG --digest FULL
```

The adapter checks the installed tag and full 64-character digest. If a tool call fails, inspect the ledger before resetting. There is no automatic cloud or classifier fallback. The usage panel shows available prompt and generated token counts, elapsed milliseconds, backend durations in nanoseconds and API dollars for this request. A missing measurement is unknown. Zero API dollars excludes local computing costs. The trace contains tool inputs, observations and decisions. It omits private review IDs and model reasoning.

The panel tests run Gradio event handlers and LangGraph with synthetic data. Their Ollama responses come from in-memory fixtures. These tests cannot verify an installed model, actual browser accessibility or a hosted service.
