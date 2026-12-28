"""Only in-memory doubles. Neither an Ollama instance nor a cloud connection is used."""
import json
import unittest
from unittest.mock import patch

import compatible
from desk import Desk

TAG = "llama3.2:3b"
DIGEST = "1" * 64
FREE = "fixture/demonstrator:free"
SCHEMA = {"type":"object","properties":{"name":{"type":"string","enum":["lookup_order"]}},
          "required":["name"],"additionalProperties":False}


def fake_choice(name="lookup_order", model=TAG):
    return {"model":model,"provider":"Fixture", "usage":{"prompt_tokens":9,"completion_tokens":4,"cost":0},
            "choices":[{"finish_reason":"stop","message":{"content":json.dumps({"name":name})}}]}


class Checks(unittest.TestCase):
    def setUp(self):
        self.http = self.enterContext(patch("compatible.http.client.HTTPConnection"))
        self.https = self.enterContext(patch("compatible.http.client.HTTPSConnection"))
        self.tags = self.enterContext(patch("ollama_local.available", return_value={TAG:DIGEST}))

    def replies(self, ctor, records, status=200):
        response = ctor.return_value.getresponse.return_value
        response.status = status
        response.read.side_effect = [json.dumps(record).encode() for record in records]

    def test_local(self):
        self.replies(self.http,[fake_choice(name) for name in ("lookup_order","retrieve_policy","preview_return")])
        c = compatible.Compatible(TAG,DIGEST)
        with Desk(sample=True,day=1,planner=c.choose) as desk:
            view = desk.ask("Return N1001")
        self.assertEqual((view["status"], view["writes"]), ("draft",0))
        self.assertEqual(self.tags.call_count,4)
        self.assertEqual(self.http.call_args.args,("127.0.0.1",11434))
        method,path,body,headers = self.http.return_value.request.call_args.args
        self.assertEqual((method,path),("POST","/v1/chat/completions"))
        self.assertNotIn("Authorization",headers)
        self.assertEqual(json.loads(body)["response_format"]["type"],"json_schema")
        self.assertEqual(c.usage[0]["prompt_eval_count"],9)
        self.https.assert_not_called()

    def test_pins(self):
        c = compatible.Compatible(TAG,DIGEST)
        self.tags.return_value = {TAG:"3"*64}
        with self.assertRaises(ValueError):
            c.obj("example",SCHEMA)
        with self.assertRaises(ValueError):
            compatible.Compatible(TAG, "short")
        with self.assertRaises(ValueError):
            compatible.Compatible("different-model", DIGEST)
        self.http.assert_not_called()
        self.https.assert_not_called()

    def test_invalid_choice_and_redirect(self):
        c = compatible.Compatible(TAG,DIGEST)
        problems = [fake_choice(model="other"),fake_choice("approve"),fake_choice(),fake_choice()]
        problems[2]["choices"][0]["finish_reason"] = "length"
        problems[3]["choices"][0]["message"]["content"] = '{"name":"ignored","name":"lookup_order"}'
        self.replies(self.http,problems)
        for _ in problems:
            with self.assertRaises(ValueError):
                c.obj("example",SCHEMA)
        self.replies(self.http,[],307)
        with self.assertRaises(ValueError):
            c.obj("example",SCHEMA)
        self.assertEqual(self.http.call_count,5)
        self.https.assert_not_called()

    def cloud(self,model=FREE,authorized=True):
        return compatible.Compatible(model,provider="openrouter",upstream="fixture",
                                     authorized=authorized,credential="classroom-mock")

    def test_cloud_blocked(self):
        with self.assertRaises(ValueError):
            self.cloud()
        for tag in ("fixture/paid","deepseek/example:free","openrouter/auto:free",FREE):
            with patch.object(compatible,"APPROVED_ROUTES",{(tag,"fixture","Fixture")}):
                with self.assertRaises(ValueError):
                    self.cloud(tag,authorized=(tag!=FREE))
        self.http.assert_not_called()
        self.https.assert_not_called()

    @patch.object(compatible,"APPROVED_ROUTES",{(FREE,"fixture","Fixture")})
    def test_fake_free_route(self):
        self.replies(self.https,[fake_choice(model=FREE)])
        c = self.cloud()
        self.assertEqual(c.obj("example",SCHEMA),{"name":"lookup_order"})
        self.assertEqual(self.https.call_args.args,("openrouter.ai",))
        method,path,body,headers = self.https.return_value.request.call_args.args
        self.assertEqual((method,path),("POST","/api/v1/chat/completions"))
        settings = json.loads(body)["provider"]
        self.assertEqual(settings["only"],["fixture"])
        self.assertFalse(settings["allow_fallbacks"])
        self.assertTrue(all(value==0 for value in settings["max_price"].values()))
        self.assertNotIn("classroom-mock",json.dumps(c.usage))
        self.http.assert_not_called()

    @patch.object(compatible,"APPROVED_ROUTES",{(FREE,"fixture","Fixture")})
    def test_cloud_response_stops(self):
        c = self.cloud()
        problems = [fake_choice(model=FREE) for _ in range(3)]
        problems[0]["usage"]["cost"] = 1
        del problems[1]["usage"]["cost"]
        problems[2]["provider"] = "Other"
        self.replies(self.https,problems)
        for _ in problems:
            with self.assertRaises(ValueError):
                c.obj("example",SCHEMA)
        self.replies(self.https,[],401)
        with self.assertRaises(ValueError):
            c.obj("example",SCHEMA)
        self.assertEqual(self.https.call_count,4)
        self.assertEqual([r["api_usd"] for r in c.usage],[1,None,0,None])
        self.http.assert_not_called()


if __name__=="__main__":
    unittest.main(verbosity=2)
