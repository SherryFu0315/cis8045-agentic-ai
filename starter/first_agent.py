"""January 4 lab. Run from starter. Use the classifier or a pinned local LLM."""
import argparse
import json
from desk import Desk, MAX_STEPS
from trained import choose as classifier
from ollama_local import Local


def run_job(desk, request, choose, allow_preview=True, method="original_payment"):
    """Student workspace. Desk owns permissions and state, not the model."""
    result = desk.start_request(request, method, preview=allow_preview)
    for step in range(MAX_STEPS):
        if result is not None:
            break
        state = desk.state_for_planner()
        call = choose(state)    # One decision based on observations so far.
        # Lab change 1. Require a current evidence ID before previewing a return.
        # Lab change 2. Print one line showing the call and observed state change.
        result = desk.step(call)
    if result is None:
        raise RuntimeError("Reached the budget before a decision was made.")
    return result


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--trained",action="store_true")
    mode.add_argument("--model")
    parser.add_argument("--digest")
    parser.add_argument("--request",default="Return N1001",
                        choices=["Status N1001","Return N1001","Return N1002","Return N1003",
                                 "Return N1004","Return N1005","Return N9999"])
    parser.add_argument("--read-only",action="store_true")
    parser.add_argument("--credit",action="store_true")
    args = parser.parse_args()
    model = None
    try:
        if args.model:
            model = Local(args.model,args.digest)
        plan = model.choose if model else classifier
        with Desk(sample=True, day=1, planner=plan) as desk:
            result = run_job(desk,args.request,plan,not args.read_only,
                             "store_credit" if args.credit else "original_payment")
        print(json.dumps({"mode":"LOCAL LLM" if model else "LOCAL CLASSIFIER",
                          "request":args.request,"status":result["status"],
                          "proposal":result["proposal"],"writes":result["writes"],
                          "evidence":result["evidence"],"trace":result["trace"],
                          "planning_ms":result["planning_wall_ms"],
                          "llm_usage":model.usage if model else [],"api_usd":0},indent=2))
    except (ValueError, OSError, KeyError, RuntimeError):
        raise SystemExit("No draft issued. Check the model, current source and permitted call.")


if __name__ == "__main__":
    main()
