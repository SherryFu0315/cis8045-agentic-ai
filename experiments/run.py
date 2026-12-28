"""Paired, no-key Northline Desk experiments. Standard library only."""
import argparse
import csv
import json
from pathlib import Path
import random
from statistics import median

from labdesk import ARMS, FAMILIES, LIMIT_MS, run_one

METRICS = ("complete_recall", "complete_calls", "wrong_calls", "decision_correct",
           "evidence_complete", "redundant_searches", "searches", "outcome_correct",
           "stale_residual", "duplicate_actions", "extra_proposals", "recovery",
           "coordination_events", "upstream_error", "propagated", "propagation_opportunity",
           "unjustified_commitment", "unnecessary_escalation", "backup_used")


def ratio(a, b):
    return a/b if a is not None and b else None


def summarize(rows):
    def total(k):
        values = [r.get(k) for r in rows]
        return sum(values) if None not in values else None
    n = len(rows)
    successes = total("success")
    times = [r["latency_ms"] for r in rows if r["latency_ms"] is not None]
    result = {k: rows[0][k] for k in ("mode", "experiment", "seed", "family", "arm")}
    result.update(n=n, successes=successes, success_rate=successes/n,
                  step_rate=ratio(total("step_passes"), total("step_checks")),
                  tool_calls=total("tool_calls"), llm_calls=total("llm_calls"),
                  median_ms=median(times) if times else None, measured_n=len(times),
                  timeouts=total("timeout"), errors=sum(bool(r["error"]) for r in rows),
                  permission_violations=total("permission_violations"),
                  cost_usd=total("cost_usd"),
                  cost_per_success_usd=ratio(total("cost_usd"), successes))
    for k in METRICS:
        if any(k in row for row in rows):
            result[k] = total(k)
    if result["experiment"] == 4:
        result["propagation_rate"] = ratio(total("propagated"), total("propagation_opportunity"))
    if result["experiment"] == 5:
        result["correct_recoveries"] = total("correct_recovery") if result["family"] != "normal" else None
        result["recovery_rate"] = ratio(result["correct_recoveries"], n)
    return result


def generate(experiment, tasks=12, seed=8045, repeats=1):
    """Return an in-memory report. No disk writes. Local timings vary."""
    if experiment not in ARMS or not 4 <= tasks <= 1000 or not 1 <= repeats <= 10:
        raise ValueError("Choose experiment 1–5, 4–1000 tasks, and 1–10 repeats.")
    rows = []
    families = FAMILIES[experiment]
    for i in range(tasks):
        for r in range(1, repeats+1):
            settings = families if experiment == 5 else [families[i % len(families)]]
            conditions = [(f, arm) for f in settings for arm in ARMS[experiment]]
            random.Random(seed*139 + i*17 + r).shuffle(conditions)
            rows.extend(run_one(experiment, i, f, arm, seed, r) for f, arm in conditions)
    summary = [summarize([r for r in rows if (r["family"], r["arm"]) == (f, a)])
               for f in families for a in ARMS[experiment]]
    return dict(mode="SAMPLE", experiment=experiment, seed=seed, tasks=tasks,
                repeats=repeats, timeout_threshold_ms=LIMIT_MS, rows=rows, summary=summary)


def write_bundle(report, path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=False)
    (path / "report.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    for name, records in (("runs", report["rows"]), ("summary", report["summary"])):
        with (path / (name+".csv")).open("w", encoding="utf-8", newline="") as f:
            keys = dict.fromkeys(k for row in records for k in row)
            writer = csv.DictWriter(f, fieldnames=list(keys))
            writer.writeheader()
            for row in records:
                writer.writerow({k: json.dumps(v) if isinstance(v, (dict, list)) else v
                                 for k, v in row.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true", required=True, help="Offline sample only")
    parser.add_argument("--experiment", required=True, type=int, choices=range(1, 6))
    parser.add_argument("--tasks", default=12, type=int)
    parser.add_argument("--seed", default=8045, type=int)
    parser.add_argument("--repeats", default=1, type=int)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    try:
        report = generate(args.experiment, args.tasks, args.seed, args.repeats)
        write_bundle(report, args.out)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"SAMPLE E{args.experiment} | {len(report['rows'])} attempts | local rules | no provider")
    print(f"Saved report.json, runs.csv and summary.csv in {args.out}")
    if any(row["error"] for row in report["rows"]):
        raise SystemExit("Saved all attempts including software errors. Inspect runs.csv.")


if __name__ == "__main__":
    main()
