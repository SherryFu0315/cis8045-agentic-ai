"""Offline checks. No cloud transport in this program."""
import unittest
from studio import Desk, CONFIG, sample_policy, build, decide
from trained import choose


class Checks(unittest.TestCase):
    def test_shareable_terminal(self):
        from pathlib import Path
        import subprocess
        import sys
        for final, writes in (("approve", 1), ("reject", 0)):
            with self.subTest(final=final):
                run = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("studio.py")),
                                      "--trained", "--day", "2"], text=True, check=True,
                                     input=f"edit\n{final}\n", capture_output=True, timeout=45)
                self.assertNotIn("proposal_id", run.stdout)
                self.assertEqual(run.stdout.count("Human reviewer ["), 2)
                self.assertIn(f'"writes": {writes}', run.stdout.rsplit("Human reviewer [", 1)[1])

    def test_planners(self):
        for plan in (sample_policy, choose):
            for request, expect in [("Status N1001","completed"), ("Return N1002","declined"),
                                    ("Return N1003","declined"), ("Return N9999","clarify"),
                                    ("Return N1001","draft")]:
                with self.subTest(request=request, planner=plan.__name__):
                    with Desk(sample=True, day=1, planner=plan) as d:
                        v = build(d,plan).invoke({"request":request}, CONFIG)["view"]
                        self.assertEqual((v["status"], v["writes"]), (expect,0))

    def test_graph(self):
        for plan in (sample_policy, choose):
            for choice in ("approve", "reject"):
                with Desk(sample=True, transport="mcp", planner=plan) as d:
                    g = build(d,plan)
                    a = g.invoke({"request":"Return N1001"}, CONFIG)
                    self.assertIn("__interrupt__", a)
                    b = decide(g,a["view"],"edit")
                    self.assertIn("__interrupt__",b)
                    self.assertEqual(d.count(),0)
                    self.assertNotEqual(a["view"]["proposal_id"],b["view"]["proposal_id"])
                    with self.assertRaises(ValueError):
                        d.review("approve",a["view"]["proposal_id"])
                    v = decide(g,b["view"],choice)["view"]
                    self.assertEqual(v["writes"],int(choice=="approve"))
                    if choice=="approve":
                        self.assertEqual(d.ledger()[0]["method"],"store_credit")

    def test_view(self):
        from panel import panel, inspect
        self.assertTrue(panel())
        self.assertEqual(inspect("Return N1001",2)["status"],"pending")
        self.assertEqual(inspect("Return N1003",1)["status"],"declined")


if __name__ == "__main__":
    unittest.main(verbosity=2)
