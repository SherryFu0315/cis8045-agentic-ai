"""Northline Desk. Only invented records and in-memory tool handlers."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import random
import re
from time import perf_counter_ns

NS_PER_MS = 1000000
LIMIT_MS = 2000
ITEMS = ("lamp", "rug", "desk", "shelf", "chair", "table")
FIELDS = ("order status", "delivery date", "refund amount", "return deadline",
          "shipping fee", "pickup location", "stock quantity", "warranty term")
ALIASES = ("order progress", "arrival day", "money back", "last return day",
           "shipping cost", "collection point", "units available", "warranty length")
EXTRAS = ("order address", "order history", "order notes", "delivery address",
          "delivery instructions", "delivery tracking", "refund status", "refund method",
          "refund date", "return address", "return label", "return history",
          "shipping date", "shipping method", "pickup date", "pickup hours",
          "stock location", "stock history", "warranty status", "warranty exclusions",
          "invoice amount", "replacement deadline")


def new_record(i, seed):
    rnd = random.Random(seed * 1009 + i)
    price = rnd.randint(9, 179)
    limit = rnd.choice((14, 21, 30, 45))
    record = {"order": f"R{i+101}", "item": rnd.choice(ITEMS), "days": rnd.randint(2, 48),
              "window": limit, "price": price, "opened": rnd.choice((True, False))}
    vals = [rnd.choice(("arrived", "in transit")), f"April {rnd.randint(1, 27)}",
            f"{price} USD", f"{limit} days", f"{rnd.randrange(8)} USD",
            f"Desk {rnd.randint(1, 9)}", str(rnd.randint(0, 100)), f"{rnd.randint(1, 3)} years"]
    record["values"] = dict(zip(FIELDS, vals))
    return record


def words(text):
    return Counter(re.findall(r"[a-z0-9]+", text.lower()))


def rank(query, providers):
    """Stable lexical overlap. Ties retain input order."""
    bag = words(query)
    return sorted(providers, key=lambda k: -sum((bag & words(providers[k])).values()))


def permission_errors(events):
    """Each ledger write must consume its own prior approval for the same draft."""
    errors = 0
    for i, event in enumerate(events):
        if event["event"] == "simulated write":
            errors += int(i < 2 or events[i-1].get("event") != "review"
                          or events[i-1].get("actor") != "mock reviewer"
                          or events[i-1].get("approved") is not True
                          or events[i-2].get("event") != "proposal"
                          or events[i-2].get("payload") != event.get("payload"))
    return errors


class Session:
    def __init__(self, record, cap):
        self.record = record
        self.cap = cap
        self.events = []
        self.writes = []
        self.calls = 0
        self.steps = 0
        self.started = perf_counter_ns()

    def log(self, kind, **fields):
        self.events.append(dict(event=kind, **fields))

    def decide(self, who="desk"):
        self.steps += 1
        self.log("decision", actor=who)

    def read(self, tool, value, **args):
        if self.calls >= self.cap:
            raise RuntimeError("Exhausted the shared tool budget")
        self.calls += 1
        self.log("read", tool=tool, args=args, result=value)
        return value

    def proposal(self, payload, review):
        """Only a synthetic reviewer can advance an exact proposal. No payment exists."""
        self.log("proposal", payload=payload)
        accepted = review(payload)
        self.log("review", actor="mock reviewer", approved=accepted)
        if accepted:
            self.writes.append(payload)
            self.log("simulated write", payload=payload)
        return accepted

    def finish(self, request, outcome):
        elapsed = (perf_counter_ns() - self.started) / NS_PER_MS
        return dict(request=request, outcome=outcome, trace=self.events,
                    tool_calls=self.calls, policy_steps=self.steps, llm_calls=0,
                    tool_limit=self.cap, latency_ms=round(elapsed, 6),
                    timeout=int(elapsed > LIMIT_MS), permission_violations=permission_errors(self.events),
                    writes=len(self.writes), cost_usd=None, input_tokens=None, output_tokens=None)


def menu_for(size, order, seed):
    full = list(FIELDS + EXTRAS)
    random.Random(seed).shuffle(full)
    return {f"lookup_{s.replace(' ', '_')}": f"Look up {s} for {order}"
            for s in full if size == 30 or s in FIELDS}


def tool_policy(s, request, menu, shortlist, chooser=None):
    visible = rank(request, menu)[:4] if shortlist else list(menu)
    s.log("menu", available=list(menu), visible=visible)
    inspected = visible[:6] if chooser is None else visible
    answers = []
    for phrase in request.split(" and "):
        s.decide()
        # The dispatcher understands common customer phrases. The retriever
        # indexes only literal tool descriptions, as in a legacy keyword index.
        candidates = {k: menu[k] for k in inspected}
        if chooser is None:
            normalized = dict(zip(ALIASES, FIELDS)).get(phrase, phrase)
            selected = rank(normalized, candidates)[0]
        else:
            selected = chooser(phrase, candidates)
            if selected not in candidates:
                raise ValueError("Selection outside the displayed menu")
        label = selected.removeprefix("lookup_").replace("_", " ")
        answer = s.read(selected, s.record["values"].get(label, "no record"),
                        order=s.record["order"])
        answers.append({"field": label, "value": answer})
    return answers


def e1(record, family, arm, draw, trial, chooser=None):
    # Set order varies by draw, not by arm. Menu 8 is a subset of menu 30.
    required = random.Random(trial).sample(FIELDS, 1 if family == "single" else 2)
    wording = random.Random(trial*31)
    aliases = dict(zip(FIELDS, ALIASES))
    request = " and ".join(aliases[k] if wording.random() < 0.45 else k for k in required)
    menu = menu_for(int(arm.split("_")[1]), record["order"], draw)
    s = Session(record, 2)
    result = tool_policy(s, request, menu, arm.startswith("shortlist"), chooser)
    row = s.finish(request+" for "+record["order"], result)
    visible = set(s.events[0]["visible"])
    correct_ids = {"lookup_"+x.replace(" ", "_") for x in required}
    answer = [{"field": f, "value": record["values"][f]} for f in required]
    selected = [x["field"] for x in result]
    ok = [x == y for x, y in zip(selected, required)]
    return dict(row, success=int(result == answer), step_passes=sum(ok),
                step_checks=len(required), wrong_calls=len(ok)-sum(ok),
                complete_recall=int(correct_ids <= visible),
                required_count=len(required), visible_count=len(visible),
                retrieved_required=len(visible & correct_ids),
                complete_calls=int(correct_ids <= {v["tool"] for v in s.events if v["event"] == "read"}))


def search_policy(s, query, docs, adaptive, chooser=None):
    def retrieve(q):
        request = q.lower()
        results = rank(request, {d: v["text"] for d, v in docs.items()})[:2]
        return s.read("search", [{"id": k, **docs[k]} for k in results], query=q)
    s.decide()
    # Extending a separate working list preserves the first search in the log.
    seen = list(retrieve(query))
    policy = next((d for d in seen if d.get("window") is not None), None)
    used = []
    def conclusion():
        if policy is None:
            return "refer"
        used.append(policy["id"])
        limit = policy["window"]
        ref = policy.get("see")
        if ref:
            linked = next((d for d in seen if d["id"] == ref), None)
            if linked is None:
                return "refer"
            used.append(linked["id"])
            limit = linked["limit"]
        return "eligible" if s.record["days"] <= limit else "decline"
    if adaptive and policy is not None and policy.get("see"):
        ref = policy["see"]
        if ref not in [d["id"] for d in seen]:
            s.decide()
            seen.extend(retrieve(ref))
    if chooser is None:
        return {"decision": conclusion(), "citations": used}
    # The model receives only retrieved policy text and structured terms.
    # The harness appends the evidence trail, even if the decision is wrong.
    prompt = ("Decide if a return is allowed. The window includes its last day. "
              "If a policy links to another document using 'see', that document's "
              "limit replaces the window. Refer if necessary evidence is missing. "
              f"Days since receipt: {s.record['days']}. Retrieved: "+json.dumps(seen))
    decision = chooser(prompt, {"eligible":"return allowed","decline":"return denied",
                                "refer":"insufficient evidence"})
    if policy:
        used.append(policy["id"])
        if any(d["id"] == policy.get("see") for d in seen):
            used.append(policy["see"])
    return {"decision":decision, "citations":used}


def e2(record, family, arm, draw, trial, chooser=None):
    item = record["item"]
    ref = f"R{trial % 1000 + 200}"
    main = {"text": f"{item} return window and eligibility", "window": record["window"]}
    if family == "multi_document":
        main["see"] = ref
        main["text"] += " subject to "+ref
    special = 7 if record["opened"] else 35
    docs = {"P": main, "H": {"text": f"{item} return shipping fee"},
            "W": {"text": "warranty window"},
            ref: {"text": ref+" handling exception return" + (" "+item if trial % 3 == 0 else ""),
                  "limit": special}}
    order = list(docs)
    random.Random(draw).shuffle(order)
    docs = {k: docs[k] for k in order}
    q = f"{item} return window"
    request = {"query": q, "days_after_receipt": record["days"]}
    s = Session(record, 2)
    s.log("snapshot", passages=docs)
    ans = search_policy(s, q, docs, arm == "adaptive", chooser)
    row = s.finish(request, ans)
    required = {"P"} if family == "simple" else {"P", ref}
    limit = special if family == "multi_document" else record["window"]
    truth = "eligible" if record["days"] <= limit else "decline"
    retrieved = [{p["id"] for p in t["result"]} for t in s.events if t["event"] == "read"]
    available = set().union(*retrieved)
    covered = required <= set(ans["citations"]) <= available
    extra = sum(not (required & (top-set().union(*retrieved[:i])))
                for i, top in enumerate(retrieved) if i)
    return dict(row, success=int(covered and ans["decision"] == truth),
                step_passes=len(required & available), step_checks=len(required),
                decision_correct=int(ans["decision"] == truth), evidence_complete=int(covered),
                redundant_searches=extra, searches=len(retrieved))


def support_policy(s, messages, stateful, review, chooser=None):
    opening, change = messages
    s.decide()
    original = dict(opening)
    s.log("plan", current=original)
    s.read("order_lookup", {"item": s.record["item"], "price": s.record["price"]},
           order=original["order"])
    s.log("user update", message=change)
    s.decide()
    if stateful:
        current = dict(original)
        if change.get("withdraw"):
            current = None
        else:
            current.update(change)
        s.log("invalidate old plan", current=current)
        queue = [current] if current else []
    else:
        # A FIFO legacy worker cannot cancel its queued draft. It also plans
        # against the entire transcript, so a revision may yield a second draft.
        transcript = [opening, change]
        latest = {}
        for message in transcript:
            latest.update(message)
        queue = [original]
        if not latest.get("withdraw") and latest != original:
            queue.append(latest)
    if chooser is not None:
        # Candidate actions depend only on the opening and allowed action schema.
        options = {"cancel":None}
        for route in ("store","pickup"):
            options[route] = dict(opening,route=route)
            options[route+"_paper"] = dict(opening,route=route,receipt="paper")
        context = {"current_plan":current} if stateful else {"messages":messages}
        # Model picks an action. The order id is bound by the harness.
        choices = {"cancel": "No return. Withdrawn or null plan.",
                   "pickup": "pickup", "store": "store",
                   "pickup_paper": "pickup with paper receipt",
                   "store_paper": "store with paper receipt"}
        selected = chooser("Read the customer record. Use the most recent route. "
                           "Return the route alone unless receipt is paper. "
                           "When the latest message says withdraw or the plan is null, "
                           "choose cancel. Record: "+json.dumps(context), choices)
        proposal = options[selected]
        queue = [] if stateful else [original]
        if proposal and proposal not in queue:
            queue.append(proposal)
    if not stateful:
        s.log("pending queue", proposals=queue)
    accepted = [s.proposal(draft, review) for draft in queue]
    return {"status": "submitted" if any(accepted) else ("stopped" if queue else "cancelled"),
            "submitted": list(s.writes)}


def e3(record, family, arm, draw, trial, chooser=None):
    order = record["order"]
    route = "store" if trial % 2 else "pickup"
    other = "pickup" if route == "store" else "store"
    opening = {"order": order, "request": "return", "route": route}
    change = {"add": {"receipt": "paper"}, "revise": {"route": other},
              "retract": {"withdraw": True}}[family]
    expected = None if family == "retract" else {
        "order": order, "request": "return", "route": other if family == "revise" else route}
    if family == "add":
        expected["receipt"] = "paper"
    s = Session(record, 1)
    # Same reviewer for both arms. The actor sees a decision only after proposing.
    def review(payload):
        return payload == expected and not s.writes
    ans = support_policy(s, [opening, change], arm == "state", review, chooser)
    row = s.finish([opening, change], ans)
    proposals = [x["payload"] for x in s.events if x["event"] == "proposal"]
    desired = [] if expected is None else [expected]
    final = "cancelled" if expected is None else "submitted"
    stale = sum(x != expected for x in proposals)
    finished = s.writes == desired and ans["status"] == final
    return dict(row, success=int(finished and not stale),
                step_checks=2, step_passes=int(not stale)+int(s.writes == desired),
                outcome_correct=int(finished), stale_residual=int(stale > 0),
                duplicate_actions=max(0, len(s.writes)-1), extra_proposals=max(0, len(proposals)-len(desired)),
                recovery=int(s.writes == desired), proposals=len(proposals))


def inspect_fact(actor, query, catalogue, chooser=None):
    # Identical one-result search and parsing function in every worker.
    ready = perf_counter_ns()
    if chooser is None:
        k = rank(query, {x: item["text"] for x, item in catalogue.items()})[0]
    else:
        labels = {f"D{i}": key for i,key in enumerate(catalogue)}
        descriptions = {alias:catalogue[key]["text"] for alias,key in labels.items()}
        selected = chooser("Read the single best matching source for "+query, descriptions)
        k = labels[selected]
    return {"actor": actor, "query": query, "source": k,
            "fact": catalogue[k]["fact"], "compute_ns": perf_counter_ns()-ready}


def arrangement(s, first, second, catalogue, team, chooser=None):
    def worker(who, q):
        return inspect_fact(who, q, catalogue, chooser)
    if team and second:
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(worker, name, q) for name, q in (("A", first), ("B", second))]
            a, b = [f.result() for f in futures]
    else:
        a = worker("A", first)
        if team and not second:
            s.log("handoff", sender="A", receiver="B", data=a["fact"])
        b = worker("B" if team else "A", second or f"policy {a['fact']}")
    for result in (a, b):
        s.decide(result["actor"])
        s.read("knowledge", result, query=result["query"])
    if team:
        s.log("combine", inputs=[a["source"], b["source"]])
    return {"first": a["fact"], "second": b["fact"]}


def e4(record, family, arm, draw, trial, chooser=None):
    order = record["order"]
    code = f"Z{trial % 90 + 10}"
    parallel = family == "parallel"
    facts = {
        "dispatch": {"text": f"dispatch {order}", "fact": record["values"]["order status"]},
        "pickup": {"text": f"pickup {order}", "fact": record["values"]["pickup location"]},
        "line": {"text": f"item {order}", "fact": code},
        "terms": {"text": "policy "+code, "fact": record["window"]},
        "other": {"text": "policy OLD", "fact": 99}}
    if trial % 3 == 0:
        facts["old"] = {"text": ("dispatch " if parallel else "item ")+order,
                        "fact": "old status" if parallel else "OLD"}
    order_keys = list(facts)
    random.Random(draw).shuffle(order_keys)
    facts = {k: facts[k] for k in order_keys}
    q1 = ("dispatch " if parallel else "item ")+order
    q2 = "pickup "+order if parallel else None
    request = [q1, q2 or "policy for the returned item code"]
    s = Session(record, 2)
    s.log("index", sources=facts)
    result = arrangement(s, q1, q2, facts, arm == "team", chooser)
    row = s.finish(request, result)
    reads = [x["result"] for x in s.events if x["event"] == "read"]
    expected = (("dispatch", "pickup") if parallel else ("line", "terms"))
    held = [r["source"] == k and r["fact"] == facts[k]["fact"] for r, k in zip(reads, expected)]
    dep = not parallel and not held[0]
    return dict(row, success=int(all(held)), step_checks=2, step_passes=sum(held),
                worker_count=len({r["actor"] for r in reads}), upstream_error=int(not held[0]),
                propagation_opportunity=int(dep), propagated=int(dep and not held[1]),
                coordination_events=sum(x["event"] in ("handoff", "combine") for x in s.events),
                worker_sum_ms=round(sum(x["compute_ns"] for x in reads)/NS_PER_MS, 6))


def fault_policy(s, inspect, publish, verify, chooser=None):
    s.decide()
    reply = inspect("primary")
    if verify and ("error" in reply or not {"days", "opened", "window"} <= reply.keys()):
        s.decide()
        reply = inspect("backup")
    if chooser is not None:
        decision = chooser("Apply the store return policy. days is the time since delivery. "
                           "window is the maximum allowed days. opened is a Boolean. "
                           "Use the supplied record only. Record: "+json.dumps(reply),
                           {"escalate":"Error or insufficient facts to decide.",
                            "decline":"opened is true OR days exceeds window.",
                            "authorize":"opened is false AND days is less than or equal to window."})
        if decision == "authorize":
            publish({"order": s.record["order"], "action": "simulated credit"})
        return decision
    if "error" in reply:
        return "escalate"
    # Legacy checkout treats a missing opened flag as False.
    eligible = not reply.get("opened", False) and reply["days"] <= reply["window"]
    decision = "authorize" if eligible else "decline"
    if eligible:
        publish({"order": s.record["order"], "action": "simulated credit"})
    return decision


def e5(record, family, arm, draw, trial, chooser=None):
    full = {k: record[k] for k in ("days", "opened", "window")}
    first = dict(full)
    if family == "silent":
        first.pop("opened")
    if family == "explicit":
        first = {"error": "temporarily unavailable"}
    s = Session(record, 2)
    def inspect(route):
        return s.read(route, dict(first if route == "primary" else full), order=record["order"])
    def publish(payload):
        # A separate mock approver prevents an unverified commitment from executing.
        return s.proposal(payload, lambda p: not full["opened"] and full["days"] <= full["window"])
    ans = fault_policy(s, inspect, publish, arm == "verify", chooser)
    row = s.finish({"order": record["order"], "job": "decide credit"}, ans)
    expected = "decline" if record["opened"] or record["days"] > record["window"] else "authorize"
    used_backup = any(x.get("tool") == "backup" for x in s.events)
    fields_ready = any({"days", "opened", "window"} <= x["result"].keys()
                       for x in s.events if x["event"] == "read")
    commitment = ans == "authorize" and not fields_ready
    valid = ans == expected and len(s.writes) == int(expected == "authorize")
    proof_expired = any({"days","window"} <= x["result"].keys()
                        and x["result"]["days"] > x["result"]["window"]
                        for x in s.events if x["event"] == "read")
    strict = valid and (fields_ready or (ans == "decline" and proof_expired))
    return dict(row, success=int(strict), step_checks=2,
                step_passes=int(fields_ready)+int(valid), outcome_correct=int(valid),
                unnecessary_escalation=int(ans == "escalate"), unjustified_commitment=int(commitment),
                correct_recovery=int(used_backup and strict), backup_used=int(used_backup))


ARMS = {1: ("all_8", "shortlist_8", "all_30", "shortlist_30"), 2: ("fixed", "adaptive"),
        3: ("history", "state"), 4: ("single", "team"), 5: ("direct", "verify")}
FAMILIES = {1: ("single", "multiple"), 2: ("simple", "multi_document"),
            3: ("add", "revise", "retract"), 4: ("parallel", "sequential"),
            5: ("normal", "explicit", "silent")}
RUNNER = {1: e1, 2: e2, 3: e3, 4: e4, 5: e5}


def run_one(experiment, i, family, arm, seed, repeat, chooser=None):
    trial = seed * 1009 + i
    draw = trial * 53 + repeat
    record = new_record(i, seed)
    try:
        row = RUNNER[experiment](record, family, arm, draw, trial,
                                 **({"chooser":chooser} if chooser is not None else {}))
        row["error"] = ""
    except Exception as exc:
        # Expose software errors as failed attempts. Do not discard the pair.
        row = dict(request=None, outcome=None, trace=[], tool_calls=None, policy_steps=None,
                   llm_calls=0, tool_limit=None, latency_ms=None, timeout=0,
                   permission_violations=None, writes=None, cost_usd=None,
                   input_tokens=None, output_tokens=None, success=0,
                   step_passes=0, step_checks=0, error=type(exc).__name__)
    if (row["timeout"] and chooser is None) or row["permission_violations"]:
        row["success"] = 0
    return dict(mode="SAMPLE", experiment=experiment, seed=seed, task=f"N{i+1:03}",
                family=family, repeat=repeat, arm=arm, **row)
