"""Offline native protocol tests. Every tag lookup and chat response is mocked."""
import json
import unittest
from unittest.mock import patch

import native_calls as agent

MODEL = "llama3.2:3b"
DIGEST = "4" * 64


def reply(name="", args=None, text=""):
    message = {"role":"assistant", "content":text, "thinking":"private fixture"}
    if name:
        message["tool_calls"] = [{"function":{"name":name,"arguments":args}}]
    return {"message":message, "model":MODEL, "done":True, "done_reason":"stop",
            "prompt_eval_count":14, "eval_count":4}


def lookup(order="N1001"):
    return reply("lookup_order", {"order_id":order})


def rule(category="standard"):
    return reply("retrieve_policy", {"category":category})


class Offline(unittest.TestCase):
    def setUp(self):
        self.chats = []
        self.responses = []
        self.digest = DIGEST
        self.api = self.enterContext(patch.object(agent.local, "api", side_effect=self.stub))

    def stub(self, path, body=None):
        if path == "tags":
            return {"models":[{"name":MODEL,"digest":self.digest}]}
        if path != "chat":
            raise AssertionError("Unexpected request")
        self.chats.append(body)
        return self.responses.pop(0)

    def run_case(self, *responses, request="Return N1001"):
        self.responses = list(responses)
        self.chats.clear()
        return agent.run(MODEL, DIGEST, request)

    def test_two_native_reads(self):
        result = self.run_case(lookup(),rule(),reply(text="ELIGIBLE"))
        self.assertEqual(result["status"],"verified")
        self.assertEqual(result["writes"],0)
        self.assertEqual(result["tool_calls"][1]["result"]["source"],"STD-v2")
        self.assertEqual(len(self.chats),3)
        self.assertEqual(self.api.call_count,6)
        for body in self.chats:
            self.assertEqual([tool["function"]["name"] for tool in body["tools"]],list(agent.READS))
            self.assertEqual(body["options"]["num_ctx"],4096)
            self.assertNotIn("format",body)
        self.assertNotIn("private fixture",json.dumps([self.chats,result]))
        messages = self.chats[-1]["messages"]
        self.assertEqual([m["role"] for m in messages],["system","user","assistant","tool","assistant","tool"])
        self.assertEqual(messages[-2]["tool_calls"][0]["function"]["arguments"], {"category":"standard"})
        self.assertEqual(messages[-1]["tool_name"],"retrieve_policy")
        self.assertEqual(json.loads(messages[-1]["content"])["source"], "STD-v2")

    def test_short_paths(self):
        for request,label in [("Status N1001","DELIVERED"),("Status N1005","IN_TRANSIT"),
                              ("Return N9999","UNKNOWN")]:
            with self.subTest(request=request):
                result = self.run_case(lookup(request.split()[1]),reply(text=label),request=request)
                self.assertEqual(result["status"],"verified")
                self.assertEqual(len(result["tool_calls"]),1)

    def test_clearance_and_wrong_final_label(self):
        result = self.run_case(lookup("N1003"),rule("clearance"),reply(text="DECLINED"),
                               request="Return N1003")
        self.assertEqual(result["status"],"verified")
        wrong = self.run_case(lookup("N1002"),rule(),reply(text="ELIGIBLE"),request="Return N1002")
        self.assertEqual((wrong["status"],wrong["response"]),("mismatch","ELIGIBLE"))

    def test_bad_calls_never_execute(self):
        for bad in [lookup("N1002"),rule(),reply("lookup_order",{"order_id":"N1001","override":True}),
                    reply("lookup_order",'{"order_id":"N1001"}'),reply("record_return",{}),
                    reply("preview_return",{}),reply(text="ELIGIBLE")]:
            result = self.run_case(bad)
            self.assertEqual((result["status"],len(result["tool_calls"]),len(self.chats)),("stopped",0,1))
        for bad in [lookup(),rule("clearance"),reply(text="ELIGIBLE")]:
            result = self.run_case(lookup(),bad)
            self.assertEqual((result["status"],len(result["tool_calls"])),("stopped",1))

    def test_unsupported_response_or_untrusted_text(self):
        many = lookup()
        many["message"]["tool_calls"] *= 2
        for bad in [many, {**lookup(),"model":"unknown"}, {**lookup(),"done_reason":"length"},
                    {**lookup(),"done":False}]:
            self.assertEqual(self.run_case(bad)["tool_calls"],[])
        result = self.run_case(lookup(),rule(),reply(text="private fixture"))
        self.assertEqual(result["status"],"stopped")
        self.assertNotIn("private fixture",json.dumps(result))

    def test_digest_change(self):
        self.digest = "9"*64
        self.assertEqual(self.run_case(lookup())["status"],"stopped")
        self.assertEqual(len(self.chats),0)
        with patch.object(agent.local, "available",side_effect=[{MODEL:DIGEST},{MODEL:self.digest}]):
            result = self.run_case(lookup(),rule())
        self.assertEqual((result["status"],len(self.chats)),("stopped",1))

    def test_unapproved_model(self):
        result = agent.run("unknown",DIGEST,"Return N1001")
        self.assertEqual(result["status"],"stopped")
        self.api.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
