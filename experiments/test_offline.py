"""Local invariants. Run with python3.11 -B -S test_offline.py -v."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import labdesk as desk
import run


class Paired(unittest.TestCase):
    def test_reset_and_blinding(self):
        for e in desk.ARMS:
            report = run.generate(e, 12, 8045, 2)
            groups = defaultdict(list)
            self.assertEqual(sum(s["n"] for s in report["summary"]), len(report["rows"]))
            for row in report["rows"]:
                groups[row["task"], row["family"], row["repeat"]].append(row)
                self.assertFalse(row["error"])
                self.assertEqual(row["mode"], "SAMPLE")
                self.assertEqual(row["permission_violations"], 0)
                self.assertEqual(row["llm_calls"], 0)
                self.assertIsNone(row["cost_usd"])
                self.assertLessEqual(row["tool_calls"], row["tool_limit"])
                self.assertEqual(row["tool_calls"], sum(v["event"]=="read" for v in row["trace"]))
                for hidden in ("family", "arm", "success", "expected", "test_case"):
                    self.assertNotIn(hidden, json.dumps(row["request"]))
            self.assertEqual(len(groups), 24 * (3 if e == 5 else 1))
            for rows in groups.values():
                self.assertCountEqual([r["arm"] for r in rows], desk.ARMS[e])
                self.assertTrue(all(r["request"] == rows[0]["request"] for r in rows))
                if e in (2, 4):
                    self.assertTrue(all(r["trace"][0] == rows[0]["trace"][0] for r in rows))
                if e == 5:
                    self.assertEqual(rows[0]["trace"][1], rows[1]["trace"][1])

    def test_menu_and_recall(self):
        rows = run.generate(1, 24)["rows"]
        for i in range(0, len(rows), 4):
            views = {r["arm"]:r["trace"][0] for r in rows[i:i+4]}
            self.assertLess(set(views["all_8"]["available"]),set(views["all_30"]["available"]))
            for n in ("8","30"):
                self.assertEqual(len(views["all_"+n]["available"]),int(n))
                self.assertEqual(views["all_"+n]["available"],views["shortlist_"+n]["available"])
                self.assertEqual(len(views["shortlist_"+n]["visible"]),4)
        for r in rows:
            self.assertEqual(r["complete_recall"], int(r["required_count"] == r["retrieved_required"]))
            self.assertLessEqual(r["success"],r["complete_calls"])

    def test_citations(self):
        for r in run.generate(2)["rows"]:
            reads = [e for e in r["trace"] if e["event"] == "read"]
            self.assertTrue(all(len(e["result"]) == 2 for e in reads))
            if len(reads) == 2:
                self.assertEqual(r["redundant_searches"], 0)
            seen = [doc["id"] for e in r["trace"] if e["event"]=="read" for doc in e["result"]]
            self.assertTrue(set(r["outcome"]["citations"]) <= set(seen))
            if r["arm"] == "fixed":
                self.assertEqual(r["searches"], 1)
            if r["success"]:
                self.assertEqual(len(r["outcome"]["citations"]), r["step_checks"])

    def test_approval_and_interrupt(self):
        for row in run.generate(3)["rows"]:
            events = [e["event"] for e in row["trace"]]
            self.assertEqual(events.index("read")+1, events.index("user update"))
            self.assertLessEqual(row["writes"],1)
            if row["request"][1].get("withdraw"):
                self.assertFalse(row["writes"])
        s = desk.Session({}, 1)
        s.proposal({"q":1}, lambda _: True)
        self.assertEqual(desk.permission_errors(s.events),0)
        s.events[-1]["payload"] = {"q":2}
        self.assertEqual(desk.permission_errors(s.events),1)

    def test_topology(self):
        for r in run.generate(4)["rows"]:
            self.assertEqual((r["tool_calls"], r["policy_steps"]),(2,2))
            self.assertEqual(r["worker_count"],1 if r["arm"]=="single" else 2)
            self.assertLessEqual(r["propagated"],r["propagation_opportunity"])

    def test_faults(self):
        rows = run.generate(5)["rows"]
        for i in range(0,len(rows),6):
            self.assertEqual(len({r["task"] for r in rows[i:i+6]}),1)
            first = {r["family"]:r["trace"][1]["result"] for r in rows[i:i+6]}
            self.assertEqual({**first["silent"], "opened": first["normal"]["opened"]},first["normal"])
            self.assertIn("error",first["explicit"])

    def test_nulls_and_failures(self):
        self.assertIsNone(run.ratio(0,0))
        with patch.dict(desk.RUNNER, {1:lambda *a: 1/0}):
            report = run.generate(1, 4)
            self.assertEqual(len(report["rows"]),16)
            self.assertTrue(all(r["error"] and not r["success"] for r in report["rows"]))
            self.assertTrue(all(r["cost_per_success_usd"] is None for r in report["summary"]))
        with patch.object(desk,"LIMIT_MS",-1):
            self.assertTrue(all(r["timeout"] and not r["success"] for r in run.generate(3,4)["rows"]))

    def test_cli(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
            for e, factor in enumerate((4,2,2,2,6),1):
                path = Path(tmp) / str(e)
                cmd = [sys.executable, "-B","-S",str(Path(__file__).with_name("run.py")),
                       "--sample","--experiment",str(e),"--tasks","12","--seed","8045","--out",str(path)]
                subprocess.run(cmd, capture_output=True, check=True)
                report = json.loads((path/"report.json").read_text())
                self.assertEqual(len(report["rows"]),factor*12)
                with (path/"runs.csv").open(newline="") as f:
                    self.assertEqual([json.loads(r["trace"]) for r in csv.DictReader(f)],
                                     [r["trace"] for r in report["rows"]])
                with (path/"summary.csv").open(newline="") as f:
                    self.assertEqual(sum(int(r["n"]) for r in csv.DictReader(f)),factor*12)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)

if __name__ == "__main__":
    unittest.main()
