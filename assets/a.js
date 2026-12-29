(() => {
  "use strict";
  function attach(box) {
    if (box.dataset.ready === "yes") return;
    const key = name => box.querySelector('[data-key="' + name + '"]');
    const button = name => box.querySelector('[data-act="' + name + '"]');
    const put = (name, text) => { box.querySelector('[data-val="' + name + '"]').textContent = text; };
    const clue = text => put("clue", text);
    let turn, version, phase, changed;

    function loop(action) {
      const request = key("order").value;
      const schema = key("schema").value;
      if (action === "change") turn = 0;
      if (action === "step") turn = Math.min(turn + 1, 3);
      const oid = request === "missing" ? "N9999" : "N1001";
      const call = 'lookup_order({"order_id":"' + oid + '"})';
      put("signature", "Valid call · " + call + ". Blocked attempts never reach a tool.");
      if (schema !== "valid") {
        const missing = schema === "none";
        const blocked = turn > 0 && !missing;
        button("step").disabled = missing || blocked;
        if (schema === "scope") {
          put("signature", 'Proposed call · lookup_order({"order_id":"N1002"}). Requested order · ' + oid + ".");
          put("fixed", blocked ? "1 attempt" : "0 attempts");
          put("adaptive", blocked ? "1 attempt" : "0 attempts");
          put("fixed-note", blocked ? "Blocked before the read." : "The field name and type are valid.");
          put("adaptive-note", blocked ? "The request names a different order. Stop." : "Check the value against the request.");
          clue(blocked ? "The schema passed. The scope check prevented a read of N1002." :
            "The call is well formed. Should the desk execute it?");
          return;
        }
        put("signature", missing ? "The model has no access to the order database. Offer a read tool or ask a person." :
            'Proposed call · lookup_order({"id":"' + oid + '"}). Required field · order_id.');
        put("fixed", blocked ? "1 attempt" : "0 attempts");
        put("adaptive", blocked ? "1 attempt" : "0 attempts");
        put("fixed-note", missing ? "No callable lookup. Stop." :
          blocked ? "Schema check failed. No order read." : "The planner proposes a field named id.");
        put("adaptive-note", missing ? "Ask a person to check the order." :
          blocked ? "Missing order_id. Stop before execution." : "Should a customer ID and an order ID share a field?");
        clue(missing ? "Neither path can establish delivery or eligibility." :
          blocked ? "Both rejected the same argument. Switch to the exact schema and try the lookup again." :
          "The description says “look up an ID.” Step once to see whether the argument is accepted.");
        return;
      }
      button("step").disabled = turn >= 3;
      const needsRule = request === "return";
      const observation = request === "missing" ? "Lookup · No matching order." : "Lookup · Delivered, standard, 14 days.";
      const plan = ["Lookup, policy, preview", observation,
                    "Policy · STD-v2 allows 30 days.", "Preview · USD 42 draft. No write."];
      const conditional = ["Check the order before choosing again.", observation, plan[2], plan[3]];
      const stop = request === "status" ? "Delivered. Status answered. Stop." : "Ask for the correct order ID. Stop.";
      const taken = needsRule ? turn : Math.min(1, turn);
      const attempts = n => n + (n === 1 ? " attempt" : " attempts");
      put("fixed", attempts(turn));
      put("adaptive", attempts(taken));
      put("fixed-note", needsRule || turn < 2 ? plan[turn] :
        (turn === 2 ? "Policy blocked." : "Preview blocked.") +
        (request === "status" ? " Status only." : " No verified order."));
      put("adaptive-note", needsRule || !turn ? conditional[turn] : stop);
      let text = "Both start with the same order lookup. What fact would settle this request?";
      if (turn && needsRule) text = ["", "The category supplies the next argument. Which rule applies?",
        "The item falls inside the window. A preview is allowed.",
        "Both paths reach the same draft. Try a status request or a missing order."][turn];
      if (turn && !needsRule) text = turn === 1 ?
        "The conditional desk stops now. Step again to see what the fixed list attempts." :
        "The fixed list attempted " + (turn - 1) + (turn === 2 ? " extra call." : " extra calls.") +
        " Neither desk can write.";
      clue(text);
    }

    function route() {
      const mode = key("planner").value;
      const pin = key("pin").value;
      const local = mode === "native" || mode === "compatible" || mode === "tools";
      const start = !local || pin === "match";
      put("endpoint", {trained: "Inside Python", native: "/api/chat", tools: "/api/chat", compatible: "/v1/chat/completions",
                       remote: "Hosted API"}[mode]);
      put("input", mode === "tools" ? "The model proposes the tool and arguments. Python validates both." :
        local ? "The model selects a name. Python supplies the arguments." :
        mode === "trained" ? "Five indicators. No LLM endpoint." : "No approved course route.");
      put("readiness", mode === "remote" ? "Blocked" : start ? "Ready" : "Stop");
      put("instruction", mode === "remote" ? "Do not send the request." :
          mode === "trained" ? "Use first_agent.py --trained." :
          !start ? (pin === "changed" ? "The installed build changed." : "No local service answered.") :
          mode === "tools" ? "Try optional/native_calls.py. Two reads only." :
          mode === "native" ? "Use first_agent.py with tag and digest." : "Check server memory before using compatible.py.");
      put("pin-note", local ? "Lock the approved tag and digest. A matching digest alone cannot establish tool support or available RAM." :
        mode === "trained" ? "Try changing the local model digest. Does a classifier use the model file?" :
        "There is no approved remote route or automatic fallback.");
      clue(mode === "trained" ? "The classifier predicts a tool name. Python binds the order ID and checks the call." :
           mode === "remote" ? "A local digest cannot grant cloud permission. Choose the offline classifier." :
           !start ? "No automatic fallback. Choose the local classifier explicitly or check the prepared machine." :
           mode === "tools" ? "4,096-token context. A wrong order ID must fail before the tool reads a record." :
           mode === "native" ? "With a 4,096-token context, one Mac loaded the 3B model at about 2.5 GB. This check does not run the model." :
           "The compatible client inherits the server context. At 131,072 tokens, the same 3B model loaded at 17.8 GB. Use the native path on a smaller machine.");
    }

    function source() {
      const order = key("order").value;
      const filter = key("filter").value;
      const limitK = Number(key("top").value);
      const ranked = filter === "old" ? ["STD-v1", "STD-v2", "CLR-v1"] :
        filter === "new" ? ["STD-v2", "CLR-v1"] : [order === "sale" ? "CLR-v1" : "STD-v2"];
      const found = ranked.slice(0, limitK);
      const target = order === "sale" ? "CLR-v1" : "STD-v2";
      put("ranking", "Retrieved in order · " + found.join(" → ") + ". " +
          (found[0] === target ? "The first passage applies." : found.includes(target) ?
            "The right rule is visible but the desk uses the first passage." : "The applicable rule is missing."));
      const day = {late: 45, edge: 30, sale: 8}[order];
      const clearance = order === "sale" && filter === "category";
      const limit = filter === "old" ? 60 : 30;
      const qualifies = !clearance && day <= limit;
      put("source", clearance ? "CLR-v1 · Current" : limit === 60 ? "STD-v1 · Retired" : "STD-v2 · Current");
      put("passage", clearance ? "Clearance items are final sale." : "Standard returns through day " + limit + ".");
      put("decision", qualifies ? "Would qualify" : "Would decline");
      put("reason", clearance ? "Final sale applies even on day 8." :
          "Day " + day + (day === limit ? " is included." : day < limit ?
               " falls inside " + limit + " days." : " is past " + limit + " days."));
      clue(order === "sale" ? (clearance ? "Both filters agree with the order. The shelf is final sale." :
        "Wrong category. The clearance rule excludes this shelf, even with a recent delivery.") :
        order === "edge" ? (limit === 60 ? "Right outcome, retired evidence. The current rule also includes day 30." :
        "This is the last eligible day under STD-v2.") :
        limit === 60 ? "The desk checks STD-v2. The 30-day window has closed." :
        "The active passage closes the window at day 30. The retired rule would reverse the decision.");
    }

    function gate(action) {
      let message = "A reviewer opened v1. Edit the payment method, then try that earlier approval.";
      if (phase === "Pending") {
        if (action === "changed") {
          changed = true;
          message = "The source price changed while the draft was open. Try approving the displayed USD 42.";
        }
        if (changed && (action === "approve" || action === "edit")) {
          phase = "Expired";
          message = "Price mismatch. The desk stopped before writing. Reset to start a fresh case.";
        } else if (action === "edit") {
          version++;
          message = "v" + (version - 1) + " expired. The desk rechecked the new method. Review v" + version + ".";
        }
        if (action === "stale" && version > 1) message =
          "Blocked. Approval for v" + (version - 1) + " cannot authorize v" + version + ".";
        if (action === "approve" && !changed) {
          phase = "Approved";
          message = "The terms still match. The desk recorded v" + version + ". Try the approval again.";
        }
        if (action === "reject") {
          phase = "Rejected";
          message = "The reviewer declined v" + version + ". No approval remains active.";
        }
      } else if (phase === "Approved") message = "Duplicate blocked. The desk already used this approval. The original row remains.";
      const written = phase === "Approved";
      const method = version % 2 ? "Original payment" : "Store credit";
      put("state", phase + " · v" + version);
      put("method", method);
      put("count", written ? "1 write" : "0 writes");
      put("row", written ? "N1001 · " + method + " · USD 42" : "No request recorded.");
      put("terms", changed ? "Order price changed · Draft still shows USD 42. The desk must recheck the amount." :
          "The order still matches the draft. One approval records a request. No refund is issued.");
      button("changed").disabled = phase !== "Pending" || changed;
      button("edit").disabled = button("reject").disabled = phase !== "Pending";
      button("stale").disabled = version < 2 || phase !== "Pending";
      button("approve").disabled = phase === "Rejected" || phase === "Expired";
      button("approve").textContent = written ? "Approve again" : "Approve";
      clue(message);
    }

    // Pilot fixture from run.generate(1, tasks=4, seed=19), N002. One paired task only.
    function menu() {
      const all = key("menu").value === "all";
      const size = Number(key("size").value);
      const visible = all ? size : 4;
      const [stock, pickup] = !all ? [1, 2] : size === 30 ? [9, 10] : [2, 3];
      const inspected = Math.min(visible, 6);
      const success = Math.max(stock, pickup) <= inspected;
      const names = all ? (size === 30 ?
        "order history, order status, return address, stock history, pickup date, order address" :
        "order status, stock quantity, pickup location, return deadline, warranty term, shipping fee") :
        (size === 30 ? "stock quantity, pickup location, stock location, stock history" :
          "stock quantity, pickup location, order status, return deadline");
      put("inspected", (all ? "all_" : "shortlist_") + size + " · Inspected in order · " + names + ".");
      put("sight", "2 of 2 visible");
      put("positions", "Positions " + stock + " and " + pickup + ". The desk inspects " + inspected + " of " + visible + ".");
      put("outcome", success ? "Task passed" : "Task failed");
      put("calls", success ? "Stock quantity · 43 units. Pickup location · Desk 8." :
          "Stock history and pickup date. Neither returns a record.");
      clue(success ? "Complete recall 1. Both tools were called. Zero wrong calls on this job." :
          "Complete recall 1. Both tools were beyond the inspection limit. Two wrong calls.");
    }

    function recall() {
      const visible = key("fourth").value === "place";
      const pick = key("pick");
      if (!visible && pick.value === "place") pick.value = "hours";
      pick.querySelector('option[value="place"]').disabled = !visible;
      const correct = visible && pick.value === "place";
      put("fraction", (visible ? 4 : 3) + " / 4 tools");
      put("complete", (visible ? 2 : 1) + " / 2 jobs");
      put("success", (correct ? 2 : 1) + " / 2 jobs");
      clue(pick.value === "skip" ? "No wrong call, but only one of two fields was returned. The customer still needs a location." :
        pick.value === "refund" ? "A repeated amount is one wrong call. It cannot supply a pickup location." :
        !visible ? "Job B has one wrong call. The location tool is missing. Replace pickup date before changing the call." :
        correct ? "Both jobs now pass. Job B called both required tools and returned the right fields." :
        "Both tools are visible. Job B asks for hours and never gets the pickup location.");
    }

    const draw = {loop, route, source, gate, menu, recall}[box.dataset.a];
    if (!draw) return;
    function reset() {
      box.querySelectorAll("select").forEach(control => { control.selectedIndex = 0; });
      turn = 0;
      version = 1;
      phase = "Pending";
      changed = false;
      draw("reset");
    }
    box.querySelectorAll("button[data-act]").forEach(control => {
      control.addEventListener("click", () => control.dataset.act === "reset" ? reset() : draw(control.dataset.act));
    });
    box.querySelectorAll("select").forEach(control => control.addEventListener("change", () => draw("change")));
    reset();
    box.dataset.ready = "yes";
  }
  const init = () => document.querySelectorAll(".lesson.demo .a-lab[data-a]").forEach(attach);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init, {once: true});
  else init();
})();
