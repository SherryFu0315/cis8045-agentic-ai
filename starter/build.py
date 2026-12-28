"""Your editable workbench. Copy this file before changing the two settings."""
import json

from desk import Desk
from trained import choose


# Jan 4. Start with a read-only policy assistant. Then enable a preview and
# switch the method to store_credit. Explain the extra call in the trace.
ALLOW_PREVIEW = False
METHOD = "original_payment"


def next_call(state):
    """The classifier picks a tool. You can add a domain check here."""
    call = choose(state)
    if call["name"] == "preview_return":
        passage = state["observations"]["retrieve_policy"]
        if not passage["source"] or not passage["passage"]:
            raise ValueError("A source and passage are required.")
    return call


if __name__ == "__main__":
    with Desk(sample=True, day=1, planner=next_call) as desk:
        for request in ("Status N1001", "Return N1001", "Return N1003"):
            result = desk.ask(request, METHOD, preview=ALLOW_PREVIEW)
            print(json.dumps({"request":request, "planner":"local classifier with student check",
                              "status":result["status"], "proposal":result["proposal"],
                              "trace":result["trace"], "writes":desk.count()}, indent=2))
