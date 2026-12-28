"""Run with python3.11 -B -S test_starter.py. Only the HTTP tests use loopback."""
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
import json
import threading
import unittest

from app import server_for
from desk import Desk, sample_policy
from retail import TOOLS
from trained import choose


class Core(unittest.TestCase):
    def desk(self, **options):
        return self.enterContext(Desk(sample=True, **options))

    def test_explicit_mode_and_inputs(self):
        with self.assertRaises(ValueError):
            Desk()
        d = self.desk()
        for request in ("", "return", "Return N1001 and N1002", 1, None):
            self.assertEqual(d.ask(request)["status"], "clarify")
        for method in ("wire", 123, None):
            with self.assertRaises(ValueError):
                d.ask("Return N1001", method)
        self.assertEqual(d.count(), 0)

    def test_script_and_classifier_cases(self):
        for policy in (sample_policy, choose):
            d = self.desk(planner=policy, day=1)
            for command, status, count, source in (
                    ("Status N1001", "completed", 1, []),
                    ("Return N1001", "draft", 3, ["STD-v2"]),
                    ("Return N1002", "declined", 3, ["STD-v2"]),
                    ("Return N1003", "declined", 3, ["CLR-v1"]),
                    ("Return N1004", "draft", 3, ["STD-v2"]),
                    ("Return N1005", "declined", 3, ["STD-v2", "SHIP-v1"]),
                    ("Return N9999", "clarify", 1, [])):
                result = d.ask(command)
                self.assertEqual((result["status"],result["tool_calls"],result["evidence"]),
                                 (status,count,source), command)
                self.assertIsNone(result["proposal_id"])
                self.assertEqual(result["writes"], 0)
                self.assertEqual(result["billed_usd"], 0)
            self.assertEqual(d.ask("Return N1001", preview=False)["status"], "read_only")
            self.assertEqual(d.snapshot()["tool_calls"], 2)
            with self.assertRaises(ValueError):
                d.review("approve", None)

    def test_approval_and_edit_scope(self):
        d = self.desk()
        token = d.ask("Return N1001")["proposal_id"]
        other = self.desk()
        other.ask("Return N1001")
        with self.assertRaises(ValueError):
            other.review("approve", token)
        with self.assertRaises(ValueError):
            d.ask("Return N1004")
        for args in (("accept", token), ("approve", token, "store_credit"), ("edit", token, "original_payment")):
            with self.assertRaises(ValueError):
                d.review(*args)
        revised = d.review("edit", token, "store_credit")
        self.assertEqual(revised["writes"], 0)
        self.assertNotEqual(revised["proposal_id"], token)
        with self.assertRaises(ValueError):
            d.review("approve", token)
        self.assertEqual(d.review("approve", revised["proposal_id"])["writes"], 1)
        with self.assertRaises(ValueError):
            d.review("approve", revised["proposal_id"])
        self.assertEqual(d.ask("Return N1001")["status"], "declined")
        self.assertEqual(d.ledger(), [{"order_id":"N1001","method":"store_credit","amount_cents":4200,
                                      "source":"STD-v2","decision":"approved"}])
        self.assertEqual(other.count(), 0)

    def test_double_click(self):
        d = self.desk()
        token = d.ask("Return N1004")["proposal_id"]
        def submit(_):
            try:
                return d.review("approve", token)["status"]
            except ValueError:
                return "expired"
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(list(pool.map(submit, [0, 1])), ["completed", "expired"])
        self.assertEqual(d.count(), 1)

    def test_reject(self):
        d = self.desk()
        token = d.ask("Return N1001")["proposal_id"]
        self.assertEqual(d.review("reject", token)["status"], "rejected")
        with self.assertRaises(ValueError):
            d.review("approve", token)
        self.assertEqual(d.count(), 0)

    def test_price_change(self):
        d = self.desk()
        token = d.ask("Return N1001")["proposal_id"]
        real = d.source.call
        d.source.call = lambda name, args: {**real(name,args), "amount_cents":5000}
        self.assertEqual(d.review("approve", token)["status"], "error")
        self.assertEqual(d.count(), 0)

    def test_scope(self):
        for call in (None, {"name":"record_return","args":{}},
                     {"name":"lookup_order","args":{"order_id":"N1002"}},
                     {"name":"preview_return","args":{"order_id":"N1001","method":"store_credit"}},
                     {"name":"lookup_order","args":{"order_id":"N1001"},"approve":True}):
            d = self.desk(planner=lambda state: call)
            r = d.ask("Return N1001")
            self.assertEqual((r["status"],r["tool_calls"],r["writes"]), ("error",0,0))

    def test_planner_limit(self):
        d = self.desk(planner=lambda s: {"name":"lookup_order","args":{"order_id":s["order_id"]}})
        r = d.ask("Return N1001")
        self.assertEqual((r["status"],r["planner_turns"],r["writes"]), ("error",6,0))

    def test_public_step_and_copies(self):
        d = self.desk()
        self.assertIsNone(d.start_request("Return N1003"))
        state = d.state_for_planner()
        state["order_id"] = "N1001"
        self.assertEqual(d.state_for_planner()["order_id"], "N1003")
        for _ in range(2):
            self.assertIsNone(d.step(sample_policy(d.state_for_planner())))
        self.assertEqual(d.step(sample_policy(d.state_for_planner()))["status"], "declined")
        with self.assertRaises(ValueError):
            d.step({"name":"lookup_order","args":{"order_id":"N1003"}})

    def test_mcp_discovery_and_parity(self):
        local, child = self.desk(), self.desk(transport="mcp")
        self.assertEqual(child.tools, TOOLS)
        self.assertIn("error", child.source.call("record_return", {}))
        for case in ("Return N9999", "Status N1001", "Return N1002", "Return N1001"):
            self.assertEqual(local.ask(case)["trace"], child.ask(case)["trace"])
        key = child.snapshot()["proposal_id"]
        self.assertEqual(child.review("approve", key)["writes"], 1)

    def test_lost_mcp(self):
        with Desk(sample=True,transport="mcp") as d:
            token = d.ask("Return N1001")["proposal_id"]
            d.source.proc.kill()
            d.source.proc.wait()
            self.assertEqual(d.review("approve", token)["status"], "error")
            self.assertEqual(d.count(), 0)


class Loopback(unittest.TestCase):
    def setUp(self):
        self.lab = self.enterContext(server_for(transport="mcp", planner=choose))
        worker = threading.Thread(target=self.lab.serve_forever,kwargs={"poll_interval":0.03},daemon=True)
        worker.start()
        self.addCleanup(self.lab.shutdown)

    def exchange(self, path="/", body=None, cookie="", **headers):
        con = HTTPConnection("127.0.0.1", self.lab.server_port, timeout=8)
        try:
            con.request("GET" if body is None else "POST",path,
                        json.dumps(body) if body is not None else None,
                        {"Cookie":cookie,"Content-Type":"application/json", **headers})
            response = con.getresponse()
            raw = response.read()
            if path=="/" and response.status == 200:
                self.assertIn(b'Northline Desk',raw)
                return response.getheader("Set-Cookie").split(";")[0]
            return response.status, json.loads(raw)
        finally:
            con.close()

    def test_http(self):
        one,two = self.exchange(),self.exchange()
        self.assertNotEqual(one,two)
        self.assertEqual(self.exchange("/api/state")[0],403)
        self.assertEqual(self.exchange("/api/state",cookie=one,Host="invalid")[0],403)
        self.assertEqual(self.exchange("/api/ask",{},one,Origin="http://invalid")[0],403)
        self.assertEqual(self.exchange("/api/ask",{"request":"Return N1001","approve":True},one)[0],400)
        req = {"request":"Return N1001","method":"store_credit"}
        self.assertEqual(self.exchange("/api/ask",{**req,"preview":False},one)[1]["status"],"read_only")
        key = self.exchange("/api/ask",req,one)[1]["proposal_id"]
        data = {"decision":"approve","proposal_id":key}
        self.assertEqual(self.exchange("/api/review",data,two)[0],409)
        self.assertEqual(self.exchange("/api/review",data,one)[1]["writes"],1)
        self.assertEqual(self.exchange("/api/review",data,one)[0],409)
        self.assertEqual(self.exchange("/api/state",cookie=two)[1]["writes"],0)
        self.assertEqual(self.exchange("/api/reset",{},one)[1]["writes"],0)
        self.assertEqual(self.exchange("/api/review",data,one)[0],409)


if __name__ == "__main__":
    unittest.main(verbosity=2)
