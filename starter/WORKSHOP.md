# Build the loop yourself

January 4 · Allow 35–45 minutes for this part of the code path. Work in the starter directory with a partner. Use a copy of first_agent.py. If the class computer has an approved model installed, use it. Otherwise use the local classifier. A second model, a cloud account and a coding assistant are unnecessary.

## 1. Get a decision in the terminal

~~~sh
python3.11 -B -S ollama_local.py --list
python3.11 -B -S first_agent.py --model llama3.2:3b --digest FULL_DIGEST
python3.11 -B -S first_agent.py --trained --read-only
~~~

Substitute the installed approved tag and its digest. If the service is missing, stay with --trained. That mode uses the local classifier. Save one trace and point to the observation that supplies the category. The amount is in cents. State the source ID and who may approve a return.

## 2. Write the loop in a copy

With your partner, rebuild run_job using five operations. Work from the instructions below without looking at the supplied function body. Use desk.start_request to parse and validate the request. Read desk.state_for_planner to get a fresh copy of the allowed state. Call choose exactly once per turn. Hand the proposed tool and arguments to desk.step. Stop at a result or the six-turn ceiling. Never call a function by evaluating generated text. Keep the private reviewer outside this loop.

Add one check before preview. Require the policy passage and its source, and verify that the category equals the observed order category. If either is missing or inconsistent, stop safely. Explain why the database must still verify eligibility. Add a display line after each call with the tool name, observed source when available and status. Avoid hidden reasoning, identifiers for pending approvals and credentials.

## 3. Change the job

Add one synthetic product to ORDERS in a working copy of retail.py and a matching classroom request to your copy’s permitted choices. Pick a category already covered by a current rule. Set the delivery age to the boundary. Predict what the reviewer should see. Run it and have your partner change the age by one day. Locate the first changed field and show why the final record is safe. Do not change the policy or write permissions to force a result.

## 4. Hand it to another person

Ask your partner to keep the same planner options on both runs. First add --credit to the launch command. Then run it again with --request "Return N9999". Have your partner identify the request, call, source, outcome, elapsed time and empty ledger. For the missing order, explain why there is no policy source. Restore the original fixtures before starting the common class experiments. Save your project changes separately for the January 17 freeze.

January 11 · Replace only the controller with the LangChain and LangGraph version. Discover the same tools through MCP. Add one visible field to your own copy of the Gradio decision view, such as the number of tool calls. Show your partner what changed between an edit and an approval. Preserve the permission checks in Desk.
