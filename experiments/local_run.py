"""Optional, local-only selector experiments. Requires a preinstalled, pinned model."""
import argparse
import json
from pathlib import Path
import random
import sys
from time import perf_counter

import labdesk
from run import summarize, write_bundle

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "starter"))
from ollama_local import Local, SEED, CONTEXT, LIMIT, TIMEOUT

EXPERIMENTS = (1, 2, 3, 4, 5)
DEADLINE_MS = 120000


class Selector:
    def __init__(self, local):
        self.local = local
        self.picks = []

    def __call__(self, request, options):
        schema = {"type":"object", "required":["name"], "additionalProperties":False,
                  "properties":{"name":{"type":"string", "enum":list(options)}}}
        prompt = ("Choose one option that best satisfies the customer request. "
                  "Return only a JSON object with the exact option ID in name.\n"
                  "Request: "+request+"\nOptions: "+json.dumps(options))
        # Keep the reference for this worker even if a second call starts first.
        entry = {"request":request, "options":options, "selection":None}
        self.picks.append(entry)
        choice = self.local.obj(prompt,schema)["name"]
        if not isinstance(choice,str) or choice not in options:
            raise ValueError("Selection outside offered set")
        entry["selection"] = choice
        return choice


def sum_counts(items, key):
    counts = [item.get(key) for item in items]
    return sum(counts) if counts and None not in counts else None


def attempt(local, experiment, i, family, arm, seed, repeat):
    start = perf_counter()
    chooser = Selector(local)
    offset = len(local.usage)
    row = labdesk.run_one(experiment, i, family, arm, seed, repeat, chooser)
    ms = round((perf_counter()-start)*1000, 4)
    usage = local.usage[offset:]
    late = ms > DEADLINE_MS or any(u.get("error") in ("TimeoutError","timeout") for u in usage)
    row.update(mode="OLLAMA_LOCAL", model=local.model, digest=local.digest,
               model_seed=SEED, latency_ms=ms, timeout=int(late), llm_calls=len(usage),
               input_tokens=sum_counts(usage,"prompt_eval_count"),
               output_tokens=sum_counts(usage,"eval_count"), usage=usage,
               selections=chooser.picks, api_usd=0)
    if row["timeout"] or row["error"]:
        row["success"] = 0
    return row


def generate_local(local, experiment, tasks, seed, repeats, checkpoint=None):
    if experiment not in EXPERIMENTS or not 4 <= tasks <= 100 or not 1 <= repeats <= 3:
        raise ValueError("Choose a supported experiment, 4–100 tasks and 1–3 repeats.")
    rows = []
    families = labdesk.FAMILIES[experiment]
    for i in range(tasks):
        for r in range(1, repeats+1):
            local.check()
            settings = families if experiment == 5 else [families[i % len(families)]]
            group = [(f, a) for f in settings for a in labdesk.ARMS[experiment]]
            random.Random(seed*139 + i*17 + r).shuffle(group)
            for family,arm in group:
                row = attempt(local,experiment,i,family,arm,seed,r)
                rows.append(row)
                if checkpoint is not None:
                    checkpoint.write(json.dumps(row)+"\n")
                    checkpoint.flush()
    summary = []
    for family in families:
        for arm in labdesk.ARMS[experiment]:
            group = [x for x in rows if x["family"] == family and x["arm"] == arm]
            s = summarize(group)
            s.update(model=local.model, digest=local.digest, api_usd=0,
                     input_tokens=sum_counts(group,"input_tokens"),
                     output_tokens=sum_counts(group,"output_tokens"))
            summary.append(s)
    return dict(mode="OLLAMA_LOCAL", model=local.model, digest=local.digest, experiment=experiment,
                seed=seed, tasks=tasks, repeats=repeats, model_seed=SEED, temperature=0,
                max_context=CONTEXT, max_output=LIMIT, socket_timeout_seconds=TIMEOUT,
                timeout_threshold_ms=DEADLINE_MS, rows=rows, summary=summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", choices=EXPERIMENTS, required=True, type=int)
    parser.add_argument("--tasks", type=int, default=4)
    parser.add_argument("--seed", type=int, default=8045)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--model",required=True)
    parser.add_argument("--digest",required=True)
    parser.add_argument("--out",required=True,type=Path)
    args = parser.parse_args()
    try:
        if args.out.exists():
            raise ValueError("Choose an unused output folder.")
        local = Local(args.model,args.digest)
        partial = args.out.with_name(args.out.name+".attempts.jsonl")
        with partial.open("x",encoding="utf-8") as ckpt:
            report = generate_local(local,args.experiment,args.tasks,args.seed,args.repeats,ckpt)
        write_bundle(report,args.out)
    except (OSError,ValueError) as exc:
        parser.error(str(exc))
    print(f"OLLAMA_LOCAL E{args.experiment} | {len(report['rows'])} attempts | {args.out}")
    if any(row["error"] for row in report["rows"]):
        raise SystemExit("Errors recorded. Inspect runs.csv before drawing conclusions.")


if __name__ == "__main__":
    main()
