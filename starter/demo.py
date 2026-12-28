"""Northline Desk, scripted walkthrough or an individual request."""
import argparse
import json

from desk import Desk, sample_policy


def show(label, result, desk):
    public = {k: v for k, v in result.items() if k != "proposal_id"}
    print(json.dumps({"case": label, **public, "ledger": desk.ledger()}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true", required=True)
    parser.add_argument("--day", choices=[1, 2], type=int, default=2)
    parser.add_argument("--mcp", action="store_true")
    parser.add_argument("--trained", action="store_true", help="Local classifier, synthetic / no LLM")
    parser.add_argument("--request", help="For example, Return N1001")
    parser.add_argument("--method", choices=["original_payment", "store_credit"], default="original_payment")
    parser.add_argument("--interactive", action="store_true", help="Review the single --request")
    args = parser.parse_args()
    planner = sample_policy
    if args.trained:
        from trained import choose
        planner = choose
    if args.interactive and not args.request:
        parser.error("Provide --request when using --interactive.")
    with Desk(sample=args.sample, planner=planner, transport="mcp" if args.mcp else "local", day=args.day) as desk:
        if args.request:
            r = desk.ask(args.request, args.method)
            show(args.request, r, desk)
            while args.interactive and r["status"] == "pending":
                choice = input("approve, edit, reject or stop [stop] > ").strip().lower()
                if choice not in ("approve", "edit", "reject"):
                    break
                method = None
                if choice == "edit":
                    method = ("store_credit" if r["proposal"]["method"] == "original_payment"
                              else "original_payment")
                r = desk.review(choice, r["proposal_id"], method)
                show(choice, r, desk)
            return
        # Scripted acceptance examples only. Each review is an explicit test fixture.
        for command in ("Status N1001", "Return N1002", "Return N1003", "Return N1005",
                        "Return N9999", "Return N1001"):
            result = desk.ask(command)
            show(command, result, desk)
        if args.day == 2:
            show("scripted rejection", desk.review("reject", result["proposal_id"]), desk)
            result = desk.ask("Return N1001")
            edited = desk.review("edit", result["proposal_id"], "store_credit")
            show("scripted edit", edited, desk)
            show("scripted approval", desk.review("approve", edited["proposal_id"]), desk)


if __name__ == "__main__":
    main()
