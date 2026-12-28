"""Offline contract and blinding checks. Uses no network or installed model."""
from io import StringIO
import json
from unittest.mock import patch
import unittest

import local_run


class StandIn:
    model = "mock"
    digest = "0"*64

    def __init__(self):
        self.usage = []

    def check(self):
        return None

    def obj(self,prompt,schema):
        for label in ('"success"', '"family"', '"arm"', '"expected"', 'test_case',
                      '"stale_residual"', '"evidence_complete"', '"propagated"',
                      '"unjustified_commitment"', '"complete_recall"'):
            if label in prompt:
                raise ValueError("Hidden scoring field")
        self.usage.append(dict(prompt_eval_count=5,eval_count=2,elapsed_ms=10,error=""))
        return {"name":schema["properties"]["name"]["enum"][0]}


class Contracts(unittest.TestCase):
    def test_concurrent_selections(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        rendezvous = Barrier(2)
        class Both:
            def obj(self, prompt, schema):
                rendezvous.wait(timeout=4)
                return {"name":schema["properties"]["name"]["enum"][0]}
        choose = local_run.Selector(Both())
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda q: choose(q,{q:q}), ("left","right")))
        self.assertEqual(results, ["left","right"])
        self.assertEqual(len(choose.picks), 2)
        for p in choose.picks:
            self.assertEqual(p["selection"], p["request"])

    def test_adapters(self):
        for experiment, calls in enumerate((24,8,8,16,24),1):
            local = StandIn()
            out = StringIO()
            report = local_run.generate_local(local,experiment,4,8045,1,out)
            rows = report["rows"]
            self.assertEqual(len(out.getvalue().splitlines()),len(rows))
            self.assertEqual(len(local.usage),calls)
            self.assertFalse(any(r["error"] for r in rows))
            self.assertEqual(sum(r["llm_calls"] for r in rows),calls)
            self.assertEqual(sum(r["input_tokens"] for r in rows),5*calls)
            self.assertEqual(sum(r["output_tokens"] for r in rows),2*calls)
            self.assertEqual(sum(r["permission_violations"] for r in rows),0)
            self.assertEqual(sum(r["n"] for r in report["summary"]),len(rows))
            for row in rows:
                self.assertEqual(row["mode"],"OLLAMA_LOCAL")
                if experiment == 1:
                    self.assertEqual(len(row["selections"][0]["options"]),row["visible_count"])
                if experiment == 4:
                    for step in row["selections"]:
                        self.assertTrue(all(k.startswith("D") for k in step["options"]))
                if experiment == 5 and row["family"]=="silent" and row["arm"]=="direct":
                    self.assertNotIn('"opened"',row["selections"][0]["request"])
            self.assertEqual(json.loads(out.getvalue().splitlines()[0]),rows[0])

    def test_timeout_and_bad_choice(self):
        local = StandIn()
        def timeout(*args):
            local.usage.append({"error":"TimeoutError"})
            raise TimeoutError()
        with patch.object(local,"obj",timeout):
            row = local_run.attempt(local,1,0,"single","all_8",11,1)
            self.assertEqual((row["timeout"],row["success"],row["llm_calls"]),(1,0,1))
            self.assertIsNone(row["input_tokens"])
        with patch.object(local,"obj",return_value={"name":"not_offered"}):
            row = local_run.attempt(local,1,0,"single","all_8",11,1)
            self.assertEqual((row["success"],row["error"]),(0,"ValueError"))

    def test_lock(self):
        local = StandIn()
        with patch.object(local,"check",side_effect=ValueError("changed digest")):
            with self.assertRaises(ValueError):
                local_run.generate_local(local,1,4,10,1)
            self.assertFalse(local.usage)


if __name__=="__main__":
    unittest.main()
