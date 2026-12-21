import os
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from app.main import app, ROOT, valid_refs
from app.engine import calculate, rank, cosine


class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        env = patch.dict(os.environ, FINSIGHT_DB=temp.name+"/test.db")
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(app)

    def test_upload(self):
        data = (ROOT/"examples/Cedar.pdf").read_bytes()
        for status in [200,409]:
            r = self.client.post("/reports",files={"file":("report.pdf",data)})
            self.assertEqual(r.status_code,status)
        self.assertEqual(self.client.get("/reports").json()[0]["pages"],4)
        self.assertEqual(self.client.delete("/reports",params={"name":"report.pdf"}).json(),[])

    def test_bad_file(self):
        self.assertEqual(self.client.post("/reports",files={"file":("x.pdf",b"no")}).status_code,422)

    def test_search(self):
        for _ in range(2):
            self.assertEqual(len(self.client.post("/demo").json()),2)
        result = self.client.post("/ask",json={"question":"freight costs","report":"Cedar.pdf"}).json()
        self.assertEqual(result["sources"][0]["page"],2)
        self.assertEqual(self.client.post("/ask",json={"question":"unobtainium"}).json()["sources"],[])

    def test_calc(self):
        self.assertEqual(calculate("growth",20,15,1),-25)
        self.assertEqual(calculate("margin",-5,20,1),-25)
        self.assertEqual(calculate("cagr",800,1058,2),15)
        self.assertEqual(self.client.post("/calculate",json={"kind":"growth","a":0,"b":1}).status_code,422)

    def test_refs(self):
        self.assertFalse(valid_refs("Test [3]",2))
        self.assertFalse(valid_refs("No citations",2))
        self.assertTrue(valid_refs("Test [1] [2]",2))

    def test_dense_and_fusion(self):
        self.assertEqual(list(cosine([1,0],[[1,0],[0,0]])),[1,0])
        rows=[{"body":"rent"},{"body":"income"}]
        def mock_embed(texts):
            return [[1,0] if t=="income" else [0,1] for t in texts]
        for method in ["dense","hybrid"]:
            self.assertEqual(rank("income",rows,method,mock_embed)[0],rows[1])

    @patch("app.main.ollama",return_value={"response":"Costs [99]"})
    def test_invalid_generation(self, model):
        self.client.post("/demo")
        response=self.client.post("/ask",json={"question":"freight","generate":True})
        self.assertIn("No usable",response.json()["answer"])

    @patch.dict(os.environ, {"GEMINI_API_KEY":"dummy"})
    @patch("app.cloud.httpx.post")
    def test_cloud(self, post):
        self.client.post("/demo")
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"candidates":[{"content":{"parts":[{"text":"Higher freight costs [1]"}]}}]}
        payload = {"question":"freight","provider":"gemini","generate":True}
        self.assertEqual(self.client.post("/ask",json=payload).json()["answer"],"Higher freight costs [1]")
        self.assertNotIn("dummy",post.call_args.args[0])
        post.return_value.status_code = 429
        self.assertEqual(self.client.post("/ask",json=payload).status_code,429)

    @patch("app.cloud.httpx.post")
    def test_offline_default(self, post):
        self.client.post("/demo")
        self.client.post("/ask",json={"question":"freight"})
        post.assert_not_called()
