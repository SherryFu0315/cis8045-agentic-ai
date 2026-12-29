# Optional lab · Can a local model supply the tool arguments?

In the core lab, the model chooses a tool name and Python fills in the arguments. Here the local model proposes both through Ollama’s native `tool_calls` field. Python validates the exact order ID and category, executes each permitted read and sends the observed result back to the model. No write, approval or refund is available.

**Evidence boundary.** The earlier 14/14 result belongs to the separate constrained-selection check. It gives no measured pass rate for this native loop. The offline tests below use scripted replies and establish only how the controller handles them.

## Try it

Start in the extracted `starter` directory. On Windows, replace `python3.11` with `py -3.11`. No framework packages are needed.

```sh
python3.11 -B -S optional/test_native_calls.py
```

For a model run, use only an instructor-approved machine with a local Ollama service and an already installed model. List the available course tags, then replace the example tag and FULL_DIGEST with a matching pair. If no model is available, stop after the offline tests.

```sh
python3.11 -B -S ollama_local.py --list
python3.11 -B -S optional/native_calls.py --model llama3.2:3b --digest FULL_DIGEST --request "Return N1001"
```

**Read the trace.** Find the argument that came from the request. Which argument came from an earlier observation? Compare the returned label with the policy passage. The controller reports `verified` when the public label matches the local rule, `mismatch` when it disagrees, and `stopped` for incomplete evidence or a protocol failure. Keep failures. Some local models may return plain text or unsupported tool calls.

The only tools are `lookup_order` and `retrieve_policy`. A status request needs just the first. The client allows three chat turns, one call per turn and no repeated tool. It checks the digest before each turn, uses a 4,096-token context and stays on 127.0.0.1. There is no fallback or automatic retry. Usage records include client chat time in milliseconds and reported token counts when available. A zero API fee excludes computing costs. The output omits hidden reasoning and unrestricted model text.
