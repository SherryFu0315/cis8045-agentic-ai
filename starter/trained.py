"""Small, local, supervised next-tool model. Synthetic demonstrations only.
The learned part is the tool name. Argument binding and permission checks are code.
"""
from math import exp

LABELS = ("lookup_order", "retrieve_policy", "preview_return")
# A state vector contains bias, return intent, order observed, passage observed,
# and preview permission. Rows represent training demonstrations, never case IDs.
DEMO = [
    ((1,0,0,0,0), 0), ((1,0,0,0,1), 0),
    ((1,1,0,0,0), 0), ((1,1,0,0,1), 0),
    ((1,1,1,0,0), 1), ((1,1,1,0,1), 1),
    ((1,1,1,1,1), 2),
]


def score(x, w):
    return sum(v * a for v, a in zip(x, w))


def train(rows):
    weights = [[0.0]*5 for _ in LABELS]
    for epoch in range(100):
        for x, target in rows:
            s = [score(x,w) for w in weights]
            z = [exp(u-max(s)) for u in s]
            for i, w in enumerate(weights):
                residual = (target == i) - z[i]/sum(z)
                for j, v in enumerate(x):
                    w[j] += 0.25 * residual * v
    return weights


WEIGHTS = train(DEMO)


def choose(state):
    seen = state["observations"]
    offered = {t["name"] for t in state["tools"]}
    x = (1, int(state["intent"] == "return"), int("lookup_order" in seen),
         int("retrieve_policy" in seen), int("preview_return" in offered))
    label = max(range(3), key=lambda i: score(x, WEIGHTS[i]))
    name = LABELS[label]
    if name not in offered:
        raise ValueError("Tool unavailable")
    if name == "retrieve_policy":
        args = {"category": seen["lookup_order"]["category"]}
    else:
        args = {"order_id":state["order_id"]}
        if name == "preview_return":
            args["method"] = state["method"]
    return {"name":name, "args":args}
