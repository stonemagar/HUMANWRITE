"""Integration tests use a synthetic local fake Ollama; no actual model required."""
import json
import threading
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import app

MODEL = "fake-local:3b"
ORIGINAL = "The database recovery target is one hour. It has not been tested."
REVISED = "The database has a one-hour recovery target. Recovery testing is pending."

class FakeOllama(BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def send_json(self, value, status=200):
        data = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path == "/api/tags":
            self.send_json({"models": [
                {"name": MODEL, "size": 100000, "details": {"format": "gguf"}},
                {"name": "remote:cloud", "size": 100, "details": {"format": "gguf"}},
                {"name": "remote-alias", "size": 100, "remote_host": "https://example.invalid", "details": {"format": "gguf"}},
                {"name": "metadata-only", "size": 0, "details": {"format": "gguf"}},
                {"name": "non-gguf", "size": 100, "details": {"format": "other"}}
            ]})
        else:
            self.send_json({},404)
    def do_POST(self):
        self.server.calls.append(self.path)
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/show":
            self.send_json(self.server.details)
        elif self.path == "/api/chat":
            self.server.last_chat = request
            self.send_json(self.server.reply)
        else:
            self.send_json({},404)

class LocalAppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fake = ThreadingHTTPServer(("127.0.0.1", 0), FakeOllama)
        cls.fake_thread = threading.Thread(target=cls.fake.serve_forever, daemon=True)
        cls.fake_thread.start()
        cls.patch = patch.object(app, "OLLAMA", f"http://127.0.0.1:{cls.fake.server_port}")
        cls.patch.start()
        cls.server = app.create_server(0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.fake.shutdown()
        cls.fake.server_close()
        cls.patch.stop()
    def setUp(self):
        self.fake.calls = []
        self.fake.last_chat = None
        self.fake.details = {"capabilities":["completion"],"model_info":{"llama.context_length":131072}}
        self.fake.reply = {"done":True,"done_reason":"stop","message":{"content":json.dumps({"status":"edited","text":REVISED,"note":"The target and unverified status were retained."})}}
    def get(self, path, **headers):
        with urlopen(Request(self.base+path, headers=headers),timeout=5) as response:
            return response.status, response.read()
    def post(self, **changes):
        payload = dict(model=MODEL, mode="GENERAL", scope="light", text=ORIGINAL, sources="", instructions="", context=32768, local_only_confirmed=True)
        payload.update(changes)
        req = Request(self.base+"/api/rewrite", json.dumps(payload).encode(),
                      {"Content-Type":"application/json","X-Humanwrite-Request":"1","Origin":self.base})
        with urlopen(req, timeout=5) as response:
            return json.loads(response.read())
    def test_assets(self):
        self.assertIn(b"Writing workspace", self.get("/")[1])
        self.assertIn(b"refreshModels", self.get("/app.js")[1])
        with self.assertRaises(HTTPError) as exc: self.get("/HUMANWRITE.md")
        self.assertEqual(exc.exception.code,404)
    def test_downloaded_model_filter(self):
        status, data = self.get("/api/models")
        self.assertEqual(status,200)
        self.assertEqual([m["name"] for m in json.loads(data)["models"]], [MODEL])
    def test_complete_protocol_used(self):
        response = self.post()
        self.assertEqual(response["text"],REVISED)
        self.assertEqual(response["protocol_sha256"], app.PROTOCOL_SHA256)
        chat = self.fake.last_chat
        self.assertIn(app.PROTOCOL_FILE.read_text(), chat["messages"][0]["content"])
        self.assertEqual(chat["options"]["num_ctx"],32768)
        self.assertFalse(chat["stream"])
        self.assertNotIn("tools", chat)
        self.assertEqual(json.loads(chat["messages"][1]["content"])["draft_to_edit"], ORIGINAL)
    def test_audit_cannot_rewrite(self):
        with self.assertRaises(HTTPError) as exc: self.post(mode="AUDIT")
        self.assertEqual(exc.exception.code,502)
    def test_valid_audit(self):
        self.fake.reply["message"]["content"] = json.dumps({"status":"audit","text":ORIGINAL,"note":"No material defects identified in this synthetic case."})
        self.assertEqual(self.post(mode="AUDIT")["text"],ORIGINAL)
    def test_hold_cannot_change_draft(self):
        self.fake.reply["message"]["content"] = json.dumps({"status":"hold","text":REVISED,"note":"Missing source."})
        with self.assertRaises(HTTPError) as exc: self.post()
        self.assertEqual(exc.exception.code,502)
    def test_valid_hold(self):
        self.fake.reply["message"]["content"] = json.dumps({"status":"hold","text":ORIGINAL,"note":"Source unavailable."})
        self.assertEqual(self.post()["status"],"hold")
    def test_bad_json(self):
        self.fake.reply["message"]["content"] = "not json"
        with self.assertRaises(HTTPError) as exc: self.post()
        self.assertEqual(exc.exception.code,502)
    def test_truncated_result(self):
        self.fake.reply["done_reason"]="length"
        with self.assertRaises(HTTPError) as exc: self.post()
        self.assertEqual(exc.exception.code,502)
    def test_unconfirmed_local_only_block(self):
        with self.assertRaises(HTTPError) as exc: self.post(local_only_confirmed=False)
        self.assertEqual(exc.exception.code,400)
        self.assertNotIn("/api/chat",self.fake.calls)
    def test_cloud_model_block(self):
        with self.assertRaises(HTTPError) as exc: self.post(model="remote:cloud")
        self.assertEqual(exc.exception.code,400)
        self.assertNotIn("/api/chat",self.fake.calls)
    def test_remote_model_show_block(self):
        self.fake.details["remote_host"] = "https://example.invalid"
        with self.assertRaises(HTTPError) as exc: self.post()
        self.assertEqual(exc.exception.code,400)
        self.assertNotIn("/api/chat",self.fake.calls)
    def test_model_context_too_small(self):
        self.fake.details["model_info"]["llama.context_length"] = 4096
        with self.assertRaises(HTTPError) as exc: self.post()
        self.assertEqual(exc.exception.code,400)
        self.assertNotIn("/api/chat",self.fake.calls)
    def test_invalid_scope_and_oversize(self):
        for changes in ({"scope":[]},{"text":"x"*18001},{"context":4096},{"mode":"INVALID"}):
            with self.subTest(changes=str(changes)[:40]), self.assertRaises(HTTPError) as exc: self.post(**changes)
            self.assertEqual(exc.exception.code,400)
    def test_origin_block(self):
        with self.assertRaises(HTTPError) as exc: self.get("/api/models",Origin="https://attacker.invalid")
        self.assertEqual(exc.exception.code,403)
    def test_host_block(self):
        with self.assertRaises(HTTPError) as exc: self.get("/",Host="attacker.invalid")
        self.assertEqual(exc.exception.code,403)
    def test_protocol_missing_or_modified(self):
        with TemporaryDirectory() as d:
            p = Path(d)/"HUMANWRITE.md"
            for content in (None,"incomplete"):
                if content is not None: p.write_text(content)
                with patch.object(app,"PROTOCOL_FILE",p),self.assertRaises(HTTPError) as exc: self.post()
                self.assertEqual(exc.exception.code,503)
    def test_no_csrf_header(self):
        req = Request(self.base+"/api/rewrite", b"{}", {"Content-Type":"application/json","Origin":self.base})
        with self.assertRaises(HTTPError) as exc: urlopen(req, timeout=3)
        self.assertEqual(exc.exception.code,403)

if __name__ == "__main__":
    unittest.main()
