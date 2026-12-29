# One task, two local interfaces

For class, start with the native Ollama client in first_agent.py. It requests a 4,096-token context. The compatible endpoint can inherit a much larger server default, increasing memory use even for a short prompt. If memory is tight, stop the run and switch to the supplied sample.

The optional [compatible selector](compatible.py) sends a Chat Completions request to the local Ollama server. The native [Ollama selector](ollama_local.py) uses the same tool prompt and binds order identifiers from the same trusted state. Both use synthetic orders. This CLI ends at a draft or a refusal.

## Local exercise

From the starter folder, first run the offline tests. They replace both network transports and the installed-model lookup with in-memory fixtures.

```sh
python3.11 -B -S test_compatible.py
```

Use the next commands only with a prepared local server. Select an already installed course model. Replace FULL with the matching 64-character digest. The example tag is the local default. If it is missing, use the trained classifier in [the core walkthrough](README.md).

```sh
python3.11 -B -S ollama_local.py --list
python3.11 -B -S compatible.py --provider local --model llama3.2:3b --digest FULL_DIGEST --request "Return N1001"
```

The client checks the tag against the native local inventory before every call and posts to `127.0.0.1:11434/v1/chat/completions`. Redirects, model changes, truncation and choices outside the offered menu stop the run. An unsupported response format is a failed attempt. There is no automatic retry, model download, or fallback. Preserve the failure.

**What to inspect.** Did the planner look up N1001, retrieve STD-v2 and preview a $42 request? Compare the tool order and final state with the native run. API usage rows contain reported input and output token counts when available, wall time in milliseconds and the API charge in dollars. Missing counts are unknown. A zero local API charge excludes machine and energy costs. The two interfaces can differ in context handling and token accounting. Keep the selected interface fixed within paired runs.

In Python, use `Compatible("llama3.2:3b", digest)`. Its `choose(state)` binds arguments from the desk. Its `obj(prompt, schema)` accepts the course schema for one field named `name` with a finite string menu. This is a constrained selector. It does not implement the full provider SDK.

## Instructor boundary

OpenRouter is disabled in the distributed package. The instructor allowlist is empty. No hosted account, route or free availability has been verified. An instructor would first have to verify a specific free model ID, one exact upstream slug and the corresponding returned provider name, course approval, retention terms, parameter support and a dedicated course credential with spending disabled. Only an instructor-controlled copy may add that exact tuple to `APPROVED_ROUTES`. Never use a personal account, buy credits or enter a credential into an argument, file or trace.

For that separately approved copy, the command form is `python3.11 -B -S compatible.py --provider openrouter --model MAKER/MODEL:free --upstream SLUG --authorized`. The client checks the allowlist before prompting privately. It sends synthetic data only to the fixed OpenRouter endpoint, requests one upstream with fallback disabled and zero price caps, and stops if the response does not confirm the pinned route and zero cost. A response check happens after a request. Only an independently enforced account spending block can prevent a charge. Cloud routes are outside the required experiments.

Gemini remains an unimplemented extension. A future adapter would need the same finite-choice schema, pinned course model, preapproved data handling, independently enforced spending controls, validated usage and a failure path without retries. This package makes no Gemini requests.
