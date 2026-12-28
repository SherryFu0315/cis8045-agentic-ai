"""Northline Desk. Explicit state, observation-driven planning and a private ledger."""
from copy import deepcopy
from dataclasses import dataclass
import re
import secrets
import sqlite3
import threading
from time import perf_counter

from mcp_local import Client
from retail import METHODS, TOOLS, Retail

MAX_STEPS = 6


def sample_policy(state):
    """Deterministic stand-in for a model. The model option can supply this same interface."""
    seen = state["observations"]
    if "lookup_order" not in seen:
        return {"name": "lookup_order", "args": {"order_id": state["order_id"]}}
    if "retrieve_policy" not in seen:
        category = seen["lookup_order"]["category"]
        return {"name": "retrieve_policy", "args": {"category": category}}
    return {"name": "preview_return",
            "args": {"order_id": state["order_id"], "method": state["method"]}}


@dataclass(frozen=True)
class Proposal:
    key: str
    order_id: str
    method: str
    amount_cents: int
    source: str

    def fields(self):
        return {"order_id": self.order_id, "method": self.method,
                "amount_cents": self.amount_cents, "source": self.source}


class Desk:
    """One private local classroom session. Use from a with block."""
    def __init__(self, *, sample=False, transport="local", planner=sample_policy, day=2):
        if not sample:
            raise ValueError("This synthetic desk requires sample=True.")
        if day not in (1, 2) or transport not in ("mcp", "local"):
            raise ValueError("Choose day 1 or 2 and local or mcp transport.")
        self.day = day
        self.transport = transport
        self.planner = planner
        self.lock = threading.RLock()
        self.source = Client() if transport == "mcp" else Retail()
        self.tools = deepcopy(self.source.tools if transport == "mcp" else TOOLS)
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.execute("CREATE TABLE returns(order_id TEXT PRIMARY KEY, method TEXT, "
                        "amount_cents INTEGER, source TEXT, decision TEXT)")
        self._pending = None
        self._clear()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        with self.lock:
            self._pending = None
            self.db.close()
            self.source.close()

    def _clear(self):
        self._state = {}
        self._trace = []
        self._evidence = []
        self._status = "ready"
        self._answer = "Choose a synthetic request."
        self._draft = None
        self._elapsed_ms = 0.0
        self._calls = 0
        self._turns = 0

    def count(self):
        with self.lock:
            return self.db.execute("SELECT COUNT(*) FROM returns").fetchone()[0]

    def ledger(self):
        with self.lock:
            cols = ("order_id", "method", "amount_cents", "source", "decision")
            return [dict(zip(cols, row)) for row in self.db.execute("SELECT * FROM returns ORDER BY order_id")]

    def _log(self, name, args, result):
        self._trace.append({"step": len(self._trace)+1, "name": name,
                            "args": deepcopy(args), "result": deepcopy(result)})

    def _reply(self, status, answer):
        if self._status == "running":
            self._elapsed_ms = (perf_counter() - self._started) * 1000
        self._status, self._answer = status, answer
        return self.snapshot()

    def snapshot(self):
        with self.lock:
            classifier = (getattr(self.planner, "__module__", "") == "trained" and
                          getattr(self.planner, "__name__", "") == "choose")
            return deepcopy({
                "mode": "SYNTHETIC", "transport": self.transport, "day": self.day,
                "input": {k: self._state[k] for k in ("request", "method", "preview") if k in self._state},
                "planner": "scripted" if self.planner is sample_policy else
                           ("local classifier, synthetic / no LLM" if classifier else "adapter"),
                "status": self._status, "answer": self._answer,
                "proposal_id": self._pending.key if self._pending else None,
                "proposal": self._pending.fields() if self._pending else self._draft,
                "evidence": self._evidence, "writes": self.count(),
                "trace": self._trace, "tool_calls": self._calls, "planner_turns": self._turns,
                "planning_wall_ms": round(self._elapsed_ms, 3),
                "billed_usd": 0 if self.planner is sample_policy or classifier else None,
            })

    @staticmethod
    def _permitted(state, call):
        """Data boundaries stay here even when a model selects the next tool."""
        if type(call) is not dict or set(call) != {"name", "args"}:
            return False
        seen = state["observations"]
        name, args = call["name"], call["args"]
        oid = state["order_id"]
        if name == "lookup_order":
            return args == {"order_id": oid}
        if name == "retrieve_policy":
            return (state["intent"] == "return" and "lookup_order" in seen and
                    args == {"category": seen["lookup_order"]["category"]})
        if name == "preview_return":
            return (state["intent"] == "return" and "retrieve_policy" in seen and
                    args == {"order_id": oid, "method": state["method"]})
        return False

    def start_request(self, request, method="original_payment", *, preview=True):
        """Start one run. Return a clarification snapshot or None if the planner may step."""
        with self.lock:
            if self._pending:
                raise ValueError("Approve or reject the pending request first.")
            if method not in METHODS or type(preview) is not bool:
                raise ValueError("Check the return method and permission.")
            self._clear()
            match = (re.fullmatch(r"(status|return)\s+(N[0-9]{4})", request.strip(), re.I)
                     if isinstance(request, str) and len(request) <= 32 else None)
            if not match:
                return self._reply("clarify", "Use Status N1001 or Return N1001. Use a sample order only.")
            intent, oid = match[1].lower(), match[2].upper()
            self._state = {"request": intent.title()+" "+oid, "order_id": oid, "intent": intent,
                           "method": method, "preview": preview, "observations": {},
                           "tools": [deepcopy(t) for t in self.tools
                                     if preview or t["name"] != "preview_return"]}
            self._status = "running"
            self._answer = "Waiting for the next tool call."
            self._started = perf_counter()
            return None

    def state_for_planner(self):
        """Return an isolated copy of task state. No approval tokens or ledger."""
        with self.lock:
            return deepcopy(self._state)

    def ask(self, request, method="original_payment", *, preview=True):
        with self.lock:
            result = self.start_request(request, method, preview=preview)
            while result is None:
                try:
                    action = self.planner(self.state_for_planner())
                except Exception:
                    return self._failed()
                result = self.step(action)
            return result

    def _failed(self):
        self._log("stop", {}, {"reason": "Planner or tool unavailable"})
        return self._reply("error", "Planner or tool unavailable. No request was recorded.")

    def step(self, call):
        """Validate one planner choice. None means continue, a snapshot means stop."""
        with self.lock:
            if self._status != "running":
                raise ValueError("Start a new request or resolve the pending proposal.")
            state, action = self._state, deepcopy(call)
            self._turns += 1
            if not self._permitted(state, action):
                self._log("stop", {}, {"reason": "Call outside the allowed scope"})
                return self._reply("error", "Unexpected call. Stopped before execution.")
            name, args = action["name"], action["args"]
            try:
                value = self.source.call(name, args)
            except Exception:
                return self._failed()
            self._calls += 1
            self._log(name, args, value)
            if "error" in value:
                return self._reply("clarify", "No matching order or policy. Ask a person to check.")
            state["observations"][name] = value
            if name == "lookup_order" and state["intent"] == "status":
                return self._reply("completed", value["item"] + " · " + value["status"] + ".")
            if name == "retrieve_policy":
                self._evidence.append(value["source"])
                if not any(t["name"] == "preview_return" for t in state["tools"]):
                    return self._reply("read_only", "Policy retrieved. Enable preview to check eligibility.")
            if name == "preview_return":
                if value["source"] not in self._evidence:
                    self._evidence.append(value["source"])
                if not value["eligible"]:
                    return self._reply("declined", value["reason"])
                prior = self.db.execute("SELECT 1 FROM returns WHERE order_id=?",
                                        (state["order_id"],)).fetchone()
                if prior:
                    return self._reply("declined", "A return request already exists for this order.")
                if self.day == 1:
                    self._draft = {k: value[k] for k in ("order_id", "method", "amount_cents", "source")}
                    return self._reply("draft", "Draft only. No return request was recorded.")
                return self._pause(value)
            if self._turns >= MAX_STEPS:
                self._log("stop", {}, {"reason": "Planner step limit reached"})
                return self._reply("error", "Six planning steps used. No return request was recorded.")
            return None

    def _pause(self, preview):
        self._pending = Proposal(secrets.token_hex(12), preview["order_id"], preview["method"],
                                 preview["amount_cents"], preview["source"])
        self._log("gate", self._pending.fields(), {"decision": "pending", "writes": self.count()})
        return self._reply("pending", "A person must review the proposed return request.")

    def review(self, decision, proposal_id, method=None):
        with self.lock:
            proposal = self._pending
            if proposal is None or not isinstance(proposal_id, str) or proposal_id != proposal.key:
                raise ValueError("No matching active proposal. Refresh the desk.")
            if decision not in ("approve", "reject", "edit"):
                raise ValueError("Choose approve, reject or edit.")
            if decision == "edit":
                if method not in METHODS or method == proposal.method:
                    raise ValueError("Choose a different method and review it again.")
            elif method is not None:
                raise ValueError("Existing proposals cannot be changed during a decision.")
            self._pending = None
            self._log("review", proposal.fields(), {"reviewer": "classroom role", "decision": decision})
            if decision == "reject":
                return self._reply("rejected", "Rejected. No return request was recorded.")
            oid = proposal.order_id
            try:
                check = self.source.call("preview_return", {"order_id": oid, "method": method or proposal.method})
                self._calls += 1
                self._log("recheck", {"order_id": oid, "method": method or proposal.method}, check)
                if check != {"eligible": True, **proposal.fields(), "method": method or proposal.method}:
                    return self._reply("error", "Terms changed. Start a new request.")
                if decision == "edit":
                    return self._pause(check)
                with self.db:
                    self.db.execute("INSERT INTO returns VALUES (?,?,?,?,?)",
                                    (oid, proposal.method, proposal.amount_cents, proposal.source, "approved"))
                self._calls += 1
                self._log("record_return", proposal.fields(), {"recorded": True, "writes": self.count()})
                return self._reply("completed", "One simulated return request recorded. No refund issued.")
            except (sqlite3.Error, TimeoutError, OSError, ValueError, KeyError, TypeError):
                self._log("stop", {}, {"reason": "Check or insert failed"})
                return self._reply("error", "Check the ledger before starting another request.")
