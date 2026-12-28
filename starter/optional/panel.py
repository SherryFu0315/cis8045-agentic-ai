"""Northline Desk. Gradio Blocks, LangChain tools, LangGraph interrupts, local SQLite."""
import argparse
import atexit
import secrets
from threading import RLock

from studio import CONFIG, Desk, build, decide
from trained import choose
import gradio as gr

REQUESTS = ["Return N1001", "Status N1001", "Return N1002", "Return N1003",
            "Return N1004", "Return N1005", "Return N9999"]
METRICS = {"prompt_eval_count", "eval_count", "elapsed_ms", "api_usd",
           "total_duration", "prompt_eval_duration", "eval_duration", "load_duration"}
SAMPLE = "Local classifier · Synthetic tools · No LLM"
LOCAL = "Local Ollama model · Synthetic tools"


def metrics(model):
    if model is None:
        return {"llm_calls": 0, "api_usd": 0}
    # Keep numeric measurements only. Do not copy model text, prompts or reasoning.
    rows = model.usage
    if isinstance(rows, dict):
        rows = [rows]
    safe = [{k: v for k, v in row.items() if k in METRICS and type(v) in (int, float)}
            for row in rows if isinstance(row, dict)]
    return {"model": model.model, "digest": model.digest, "usage_records": len(safe), "calls": safe}


class Workbench:
    """One private ledger. A separate in-memory checkpointer for each new request."""
    def __init__(self, day, factory=None):
        self.factory = factory
        self.model = None
        self.graph = None
        self.desk = Desk(sample=True, day=day, planner=choose,
                         transport="mcp" if day == 2 else "local")
        self.view = self.desk.snapshot()
        self.rev = ""
        self.stopped = False

    def close(self):
        self.desk.close()
        self.graph = self.model = None

    def act(self, action, request, rev):
        if rev != self.rev or self.stopped:
            raise ValueError("Refresh the displayed decision before proceeding.")
        pending = self.view["status"] == "pending"
        if action == "run" and not pending and request in REQUESTS:
            self.model = None
            self.graph = None
            try:
                if self.factory:
                    self.model = self.factory()
                plan = self.model.choose if self.model else choose
                self.desk.planner = plan
                self.graph = build(self.desk, plan)
                result = self.graph.invoke({"request": request}, CONFIG)
            except Exception:
                return self.stop(request)
        elif action in ("edit", "approve", "reject") and pending:
            try:
                result = decide(self.graph, self.view, action)
            except Exception:
                return self.stop(self.view["input"]["request"])
        else:
            raise ValueError("Request or decision unavailable.")
        self.view = result["view"]
        if ("__interrupt__" in result) != (self.view["status"] == "pending"):
            return self.stop(request)
        self.rev = secrets.token_hex(12)
        return self.record()

    def stop(self, request):
        # No automatic retry or alternate planner. Keep the ledger available for inspection.
        self.stopped = True
        snapshot = self.desk.snapshot()
        self.view = {"status": "error", "answer": "Run stopped. Check the ledger and reset.",
                     "input": {"request": request}, "writes": self.desk.count(),
                     "trace": snapshot["trace"] if self.graph else [],
                     "day": self.desk.day, "transport": self.desk.transport}
        self.rev = secrets.token_hex(12)
        return self.record()

    def record(self):
        public = {k: v for k, v in self.view.items() if k != "proposal_id"}
        return {**public, "planner": LOCAL if self.factory else SAMPLE,
                "ledger": self.desk.ledger(),
                "usage": metrics(self.model) if self.model or not self.factory else {}}


def inspect(request, day):
    """Single preview for offline checks. Closes the ledger before returning."""
    session = Workbench(int(day))
    try:
        return session.act("run", request, "")
    finally:
        session.close()


def display(record, note=""):
    status = record["status"]
    source = ", ".join(record.get("evidence", [])) or "none"
    text = f"### {status.title()}\n{record['answer']}"
    proposal = record.get("proposal")
    if proposal:
        method = proposal["method"].replace("_", " ")
        text += (f"\n\n**{proposal['order_id']} · USD {proposal['amount_cents']/100:.2f}"
                 f" · {method}**")
    if status == "pending":
        text += "\n\nEdit switches the payment method and pauses for another review."
    if status != "ready":
        text += f"\n\nEvidence · {source}"
    if note:
        text += "\n\n**" + note + "**"
    return text


def panel(factory=None):
    # gr.State carries a server-side handle. SQLite connections and graph objects
    # stay in this app's bounded registry and never reach the browser.
    sessions, guard = {}, RLock()

    def release(key):
        with guard:
            session = sessions.pop(key, None)
            if session:
                session.close()

    def close_all():
        with guard:
            for key in list(sessions):
                release(key)

    atexit.register(close_all)

    def transition(action):
        def callback(key, rev, request, day):
            with guard:
                note = ""
                session = sessions.get(key)
                if session and session.rev != rev:
                    note = "Stale click ignored. Review the current decision."
                elif action == "reset":
                    release(key)
                    key = session = None
                elif not session and (action != "run" or rev):
                    note = "The session expired. Start a fresh request."
                else:
                    if not session:
                        if len(sessions) >= 12:
                            raise gr.Error("Local session limit reached. Restart the lab.")
                        if day not in (1, 2) or request not in REQUESTS:
                            raise gr.Error("Select one of the listed orders and days.")
                        try:
                            session = Workbench(day, factory)
                        except Exception:
                            raise gr.Error("Cannot start local tools. Check the environment.") from None
                        key = secrets.token_hex(24)
                        sessions[key] = session
                    try:
                        session.act(action, request, rev)
                    except ValueError:
                        note = "Action ignored. Review the current decision."
                record = session.record() if session else {
                    "status": "ready", "answer": "Choose an order and run a request.",
                    "writes": 0, "usage": {}, "ledger": [], "trace": []}
                pending = record["status"] == "pending"
                enabled = not pending and not (session and session.stopped)
                summary = {k: v for k, v in record.items() if k not in ("usage", "ledger")}
                return (key, session.rev if session else "", display(record, note),
                        f"**Ledger · {record['writes']} recorded**", record["ledger"],
                        summary, record["usage"], gr.update(interactive=enabled),
                        gr.update(interactive=session is None), gr.update(interactive=enabled),
                        *[gr.update(interactive=pending) for _ in range(3)])
        return callback

    with gr.Blocks(analytics_enabled=False, title="Northline Desk") as app:
        key = gr.State(None, time_to_live=3600, delete_callback=release)
        rev = gr.Textbox(value="", visible=False)
        gr.Markdown("# Northline Desk\n" + (LOCAL if factory else SAMPLE) +
                    " · Local role-play only. No funds or messages leave this desk.")
        with gr.Row():
            with gr.Column():
                request = gr.Dropdown(REQUESTS, value=REQUESTS[0], label="Request", elem_id="request")
                day = gr.Radio([("Jan 4 · Draft", 1), ("Jan 11 · MCP and review", 2)],
                               value=2, label="Session", elem_id="day")
                run = gr.Button("Run request", variant="primary", elem_id="run")
                reset = gr.Button("Reset session", elem_id="reset")
                gr.Markdown("Reset clears all rows and pending work. Reset before switching sessions.")
            with gr.Column():
                decision = gr.Markdown("### Ready\nChoose an order and run a request.", elem_id="decision")
                with gr.Row():
                    approve = gr.Button("Approve", interactive=False, elem_id="approve", variant="primary")
                    edit = gr.Button("Edit", interactive=False, elem_id="edit")
                    reject = gr.Button("Reject", interactive=False, elem_id="reject")
                writes = gr.Markdown("**Ledger · 0 recorded**", elem_id="writes")
                ledger = gr.JSON(value=[], label="Internal return requests", elem_id="ledger", open=True)
        with gr.Row():
            trace = gr.JSON(value={}, label="Decision and tool trace", elem_id="trace", open=True, buttons=["copy"])
            usage = gr.JSON(value={}, label="Model usage for this request", elem_id="usage", open=True)
        for action, button in (("run", run), ("reset", reset), ("approve", approve),
                               ("edit", edit), ("reject", reject)):
            button.click(transition(action), [key, rev, request, day],
                         [key, rev, decision, writes, ledger, trace, usage, request,
                          day, run, approve, edit, reject],
                         api_visibility="private", concurrency_limit=1,
                         concurrency_id="desk", show_progress="minimal")
    return app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sample", action="store_true")
    mode.add_argument("--model")
    parser.add_argument("--digest")
    args = parser.parse_args()
    if bool(args.digest) != bool(args.model) or (not args.sample and not args.model):
        parser.error("Use --sample or supply both --model TAG and --digest FULL.")
    factory = None
    if args.model:
        from ollama_local import Local
        factory = lambda: Local(args.model, args.digest)
    panel(factory).launch(server_name="127.0.0.1", server_port=8046, share=False,
                          inbrowser=False, enable_monitoring=False, run_history=False,
                          footer_links=[], mcp_server=False, ssr_mode=False)


if __name__ == "__main__":
    main()
