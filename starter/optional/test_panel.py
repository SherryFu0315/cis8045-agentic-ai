"""Exercise actual Gradio callbacks. The Ollama transport is replaced in memory."""
import json
import unittest
from unittest.mock import patch

from panel import panel, inspect
from gradio.state_holder import SessionState
from ollama_local import Local

TAG = "llama3.2:3b"
DIGEST = "c"*64


class Browser:
    def __init__(self, app):
        self.app = app
        self.state = SessionState(app)
        self.rev = ""
        self.events = {}
        for n, block in app.fns.items():
            # Resolve the component ID through the same config consumed by the browser.
            button_id = app.config["dependencies"][n]["targets"][0][0]
            self.events[app.blocks[button_id].elem_id] = n
            assert block.api_visibility == "private"

    async def click(self, button, request="Return N1001", day=2, rev=None):
        result = await self.app.process_api(self.events[button],
            inputs=[None,self.rev if rev is None else rev,request,day],state=self.state)
        data = [getattr(item, "root", item) for item in result["data"]]
        self.rev = data[1]
        return data


class Tests(unittest.IsolatedAsyncioTestCase):
    async def test_browser_review(self):
        app = panel()
        a,b = Browser(app), Browser(app)
        first = await a.click("run")
        self.assertFalse(first[9]["interactive"])
        self.assertTrue(first[10]["interactive"])
        self.assertIn("original payment",first[2])
        self.assertNotIn("proposal_id",json.dumps(first))
        old = a.rev
        changed = await a.click("edit")
        self.assertIn("store credit",changed[2])
        self.assertNotEqual(old,a.rev)
        ignored = await a.click("approve",rev=old)
        self.assertIn("Stale",ignored[2])
        self.assertEqual(ignored[4],[])
        other = await b.click("run")
        self.assertEqual(other[4],[])
        self.assertIn("original payment",other[2])
        rejected = await b.click("reject")
        self.assertIn("Rejected",rejected[2])
        done = await a.click("approve")
        self.assertIn("Completed",done[2])
        self.assertEqual(len(done[4]),1)
        self.assertIn("store_credit",str(done[4]))
        self.assertFalse(done[10]["interactive"])
        self.assertTrue(done[9]["interactive"])
        self.assertIn("Declined",(await a.click("run"))[2])
        self.assertEqual((await b.click("reset"))[4],[])
        self.assertEqual((await a.click("reset"))[4],[])

    async def test_draft(self):
        a = Browser(panel())
        self.assertEqual(inspect("Return N1003",day=1)["status"],"declined")
        result = await a.click("run",day=1)
        self.assertIn("Draft",result[2])
        self.assertFalse(result[10]["interactive"])
        self.assertEqual((await a.click("approve",day=1))[4],[])
        self.assertEqual(result[6],{"llm_calls":0,"api_usd":0})
        await a.click("reset")

    @patch("ollama_local.api")
    async def test_mock_model(self, api):
        answers = iter(["lookup_order","retrieve_policy","preview_return"])
        def fake(path, body=None):
            if path=="tags":
                return {"models":[{"name": TAG,"digest":DIGEST}]}
            return {"model":TAG, "message":{"content":json.dumps({"name":next(answers)}),
                                             "thinking":"hidden fixture"},
                    "prompt_eval_count":12,"eval_count":4,"total_duration":321}
        api.side_effect = fake
        a=Browser(panel(lambda:Local(TAG,DIGEST)))
        view=await a.click("run")
        self.assertEqual(view[6]["usage_records"],3)
        self.assertEqual(view[6]["calls"][0]["prompt_eval_count"],12)
        self.assertNotIn("hidden fixture",json.dumps(view))
        self.assertEqual(len((await a.click("approve"))[4]),1)
        await a.click("reset")

    @patch("ollama_local.api",side_effect=ValueError("do not expose this"))
    async def test_model_stops(self, api):
        a=Browser(panel(lambda:Local(TAG,DIGEST)))
        view=await a.click("run")
        self.assertIn("Error",view[2])
        self.assertEqual(view[4],[])
        self.assertFalse(view[10]["interactive"])
        self.assertNotIn("do not expose this",json.dumps(view))
        await a.click("reset")


if __name__=="__main__":
    unittest.main(verbosity=2)
