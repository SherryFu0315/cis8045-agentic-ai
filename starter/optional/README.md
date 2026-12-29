# Build a local agent in two meetings

Start in the extracted starter directory. Python 3.11.14 is the tested interpreter. Use python3.11 on macOS or Linux and py -3.11 on Windows. No subscription, shared login, key or online service is needed for the local path. Use a prepared machine if software installs are unavailable. Stay inside the synthetic case.

## January 4 · terminal

1. First run the [editable exercise](../README.md) and change the preview permission and payment method in a copy of build.py. The classifier learns from seven synthetic states. It uses five inputs to choose the next tool. It never reads the customer’s message directly. The harness parses only Status or Return and a synthetic identifier. On the language model path, Ollama reads the request and observations, outputs one constrained tool name, and Python binds arguments to trusted state. Changing the prompt changes what the model sees. It cannot grant a permission.
2. On a prepared machine, confirm the approved local model is already loaded or installed. Allow five minutes to list it and try a request. No download is part of class time. Keep Ollama on loopback. Use the desktop setting for local-only operation or set OLLAMA_NO_CLOUD=1 before starting your own local server. Never expose the port. The adapter accepts explicitly listed local tags only and checks the full digest before every call. Choose a suitable installed entry from the list below. If the tag is missing, switch to the classifier or a prepared machine.
3. Copy the matching full digest from the first command into the second, replacing FULL_DIGEST. Use the same tag in both sessions. The tag below is an example for a small machine with a local 3B model. Read the tool name and result in the trace. Where did the return amount come from?

~~~sh
python3.11 -B -S ollama_local.py --list
python3.11 -B -S ollama_local.py --model llama3.2:3b --digest FULL_DIGEST --request "Return N1001"
~~~

On an approved higher-memory machine, try [ministral-3:8b or :3b](https://ollama.com/library/ministral-3) if staged (about 6.0 or 3.0 GB respectively). Other options include [llama3.1:8b](https://ollama.com/library/llama3.1) (4.9 GB) and, on larger machines only, [gpt-oss:20b](https://ollama.com/library/gpt-oss) (14 GB). File size does not tell you whether the model, context, cache and operating system will fit in RAM. Use only models approved for this course. A listed model is a candidate until your own structured-output check succeeds. The [Ollama API](https://docs.ollama.com/api/chat) receives a JSON schema, a 4,096-token context, generation limit of 180, seed 8045 and temperature 0. A socket operation times out at 60 seconds. Stop after six decisions. If setup fails after ten minutes, use the classifier. Keep the failed trace.

## Prepare the framework once

An instructor can stage this environment before class. The lock file reflects the tested macOS arm64 Python 3.11 environment. Install only in an isolated environment from approved wheels. On Windows, substitute py -3.11 for python3.11 and .venv\Scripts\python.exe for .venv/bin/python. Allow 10–20 minutes plus download time on a fresh machine. If a wheel is unavailable, use the standard library path.

~~~sh
python3.11 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r optional/requirements.txt
.venv/bin/python -m pip check
.venv/bin/python -B optional/test_studio.py
.venv/bin/python -B optional/studio.py --trained --day 1
.venv/bin/python -B optional/studio.py --ollama --model llama3.2:3b --digest FULL_DIGEST --day 1
~~~

In [studio.py](studio.py), follow build() to [LangChain create_agent](https://docs.langchain.com/oss/python/langchain/agents). The model adapter emits a typed tool call. The function calls Desk.step and the actual observation becomes available to the next turn. The final status comes from the harness. The local adapter uses structured selection, with trusted argument binding. This does not establish provider-native tool support. Change one synthetic item in a working copy of retail.py, then locate the changed field in the output. Keep order IDs unique. There is no need to make a leaderboard.

## January 11 · service, state and human review

~~~sh
.venv/bin/python -B optional/studio.py --ollama --model llama3.2:3b --digest FULL_DIGEST --day 2
.venv/bin/python -B optional/panel.py --model llama3.2:3b --digest FULL_DIGEST
~~~

If you have no model weights, use --trained in place of the three Ollama options on studio.py. For panel.py, use --sample alone. Both choices run the local classifier. The command studio.py --sample runs a scripted planner. Launch one command at a time. Open http://127.0.0.1:8046/ for the Gradio panel. Never use a public share link. The [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) graph saves each request’s progress in memory. The desk keeps its ledger across requests until the session ends or you reset it. The planning node reads through the local MCP subprocess. The review node pauses before the simulated write. Edit the method and look for another pause. Only a separate approval can create the one synthetic ledger row. Reject in a new session and confirm zero writes. Close the terminal to discard the state. The reviewer is a classroom role. Production would require real authorization, persistence and audit controls.

Read the tool identity, arguments, result, source, state and elapsed time. Do not collect hidden reasoning. planning_wall_ms covers the planning loop to its first decision. It excludes human wait, startup and UI rendering. Record those separately where relevant. Ollama reports durations in nanoseconds (ns). The client measures elapsed_ms in milliseconds. Local API charge is $0. Record tokens, model, digest, hardware, software versions and wall time. Hardware, staff time and energy still have costs. An optional rental equivalent equals elapsed seconds divided by 3,600 times the stated hourly price, with units and source. Keep it separate from billed fees. Record errors and cold starts.

## Optional approved cloud demonstration only

The optional [compatible client](../COMPATIBLE.md) keeps remote access disabled until separately authorized by the instructor. It is separate from the local graph and panel. Never supply a personal or shared key. Keep free-tier availability, account authorization, upstream identity, region and budget checks separate. Do not use a routing alias, DeepSeek or paid fallback. A refusal ends the demo. Return to local mode.

The [free tier](https://openrouter.ai/docs/faq) normally allows only 50 requests a day below 10 purchased credits, and is also limited to [20 per minute](https://openrouter.ai/docs/api_reference/limits). One task may take several requests. Do not buy credits for this class. A coding assistant subscription does not pay for inference.
