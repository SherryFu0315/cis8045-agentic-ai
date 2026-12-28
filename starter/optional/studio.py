"""A LangChain planner inside a LangGraph approval loop. All tools are synthetic."""
import os
import sys
import json
import argparse
from pathlib import Path
from typing import TypedDict, Any

# This exercise does not need hosted tracing or telemetry.
os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false",
                  GRADIO_ANALYTICS_ENABLED="False", HF_HUB_OFFLINE="1",
                  HF_HUB_DISABLE_TELEMETRY="1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desk import Desk, sample_policy
from langchain.agents import create_agent
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command, interrupt

class NextTool(BaseChatModel):
    """The model selects. The tool functions below execute. Only Desk can review."""
    desk: Any
    choose: Any
    @property
    def _llm_type(self):
        return "northline-controller"

    def bind_tools(self, tools, **kwargs):
        if {tool.name for tool in tools} != {t["name"] for t in self.desk.tools}:
            raise ValueError("The client and server disagree about available tools.")
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        view = self.desk.snapshot()
        if view["status"] != "running":
            answer = AIMessage(content=view["status"])
        else:
            state = self.desk.state_for_planner()
            call = self.choose(state)
            if not self.desk._permitted(state, call):
                raise ValueError("Rejected proposed tool call")
            answer = AIMessage(content="", tool_calls=[{**call, "id": "step-"+str(len(messages))}])
        return ChatResult(generations=[ChatGeneration(message=answer)])


def build(desk, choose=sample_policy):
    def take(name, **args):
        final = desk.step({"name": name, "args": args})
        if final is not None:
            return {"status": final["status"], "answer": final["answer"]}
        return desk.state_for_planner()["observations"][name]

    def lookup_order(order_id: str) -> dict:
        """Look up an order in the synthetic database."""
        return take("lookup_order", order_id=order_id)

    def retrieve_policy(category: str) -> dict:
        """Fetch the current passage for the returned category."""
        return take("retrieve_policy", category=category)

    def preview_return(order_id: str, method: str) -> dict:
        """Check eligibility. Preview only."""
        return take("preview_return", order_id=order_id, method=method)

    runner = create_agent(NextTool(desk=desk, choose=choose),
                          tools=[lookup_order, retrieve_policy, preview_return])

    def plan(state):
        final = desk.start_request(state["request"])
        if final is None:
            runner.invoke({"messages": [{"role": "user", "content": state["request"]}]},
                          {"recursion_limit": 18})
            final = desk.snapshot()
        return {"view": final}

    def human(state):
        view = state["view"]
        # No write before interrupt(). Resuming restarts this node.
        answer = interrupt({"id": view["proposal_id"], "proposal": view["proposal"]})
        if answer.get("id") != view["proposal_id"]:
            raise ValueError("Stale decision")
        return {"view": desk.review(answer["decision"], answer["id"], answer.get("method"))}

    def route(state):
        return "review" if state["view"]["status"] == "pending" else END

    workflow = StateGraph(Session)
    workflow.add_node("plan", plan)
    workflow.add_node("review", human)
    workflow.add_edge(START, "plan")
    for node in ("plan", "review"):
        workflow.add_conditional_edges(node, route, ["review", END])
    return workflow.compile(checkpointer=InMemorySaver())


class Session(TypedDict):
    request: str
    view: dict


CONFIG = {"configurable": {"thread_id": "one-private-session"}}
def decide(graph, view, decision):
    resume = {"decision": decision, "id": view["proposal_id"]}
    if decision == "edit":
        old = view["proposal"]["method"]
        resume["method"] = "store_credit" if old == "original_payment" else "original_payment"
    return graph.invoke(Command(resume=resume), CONFIG)


def main():
    args = argparse.ArgumentParser()
    mode = args.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sample", action="store_true")
    mode.add_argument("--trained", action="store_true")
    mode.add_argument("--ollama", action="store_true")
    args.add_argument("--model")
    args.add_argument("--digest")
    args.add_argument("--day", type=int, choices=[1,2], default=1)
    args.add_argument("--request", choices=["Return N1001", "Return N1002", "Return N1003",
                                            "Status N1001", "Return N9999"], default="Return N1001")
    opts = args.parse_args()
    choose, usage = sample_policy, []
    if opts.trained:
        from trained import choose
    if opts.ollama:
        from ollama_local import Local
        local = Local(opts.model,opts.digest)
        choose, usage = local.choose, local.usage
    print("OLLAMA LOCAL / SYNTHETIC" if opts.ollama else ("LOCAL CLASSIFIER / NO LLM" if opts.trained else "SAMPLE / SCRIPTED TOOL SELECTION"))
    try:
        with Desk(sample=True, planner=choose, transport="local" if opts.day == 1 else "mcp", day=opts.day) as d:
            graph = build(d, choose)
            result = graph.invoke({"request": opts.request}, CONFIG)
            while True:
                # Keep the live approval identifier inside the graph and its reviewer.
                print(json.dumps({k: v for k, v in result["view"].items()
                                  if k != "proposal_id"}, indent=2))
                if "__interrupt__" not in result:
                    break
                decision = input("Human reviewer [approve/edit/reject], Enter rejects: ").strip().lower()
                result = decide(graph, result["view"], decision or "reject")
    except Exception:
        sys.exit("Stopped. Do not retry until you check the local state and any provider usage.")
    finally:
        if opts.ollama:
            print("Local usage. API charge $0. Time in ms, durations in ns.",json.dumps(usage))


if __name__ == "__main__":
    main()
