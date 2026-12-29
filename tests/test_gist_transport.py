import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

from planner import gist
from planner.core import build_event, empty_queue


class Handler(BaseHTTPRequestHandler):
    requests = []
    replies = []

    def do_GET(self):
        self._respond()

    def do_PATCH(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        self._respond(body)

    def _respond(self, body=""):
        Handler.requests.append({"method": self.command, "path": self.path,
                                 "headers": dict(self.headers), "body": body})
        status, payload = Handler.replies.pop(0)
        encoded = payload if isinstance(payload, bytes) else json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        if status == 429:
            self.send_header("Retry-After", "0")
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, *_args):
        pass


class GistTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def setUp(self):
        Handler.requests = []
        Handler.replies = []

    def env(self):
        return patch.dict("os.environ", {"AI_APPLE_PLANNER_GIST_ID": "fictional-gist",
                                          "AI_APPLE_PLANNER_API_BASE": self.base}, clear=False)

    def test_fetch_format_cache_headers_and_schema(self):
        q = empty_queue()
        q["calendar_events"] = [build_event("Fiction", "2027-01-05 10:00", item_id="ap-cal-mock")]
        Handler.replies = [(200, {"files": {gist.FILENAME: {"content": json.dumps(q)}}})]
        with self.env(), patch.object(gist, "_token", return_value="fictional-token"):
            received = gist.fetch()
        self.assertEqual(received["calendar_events"][0]["id"], "ap-cal-mock")
        request = Handler.requests[0]
        self.assertEqual(request["method"], "GET")
        self.assertIn("/gists/fictional-gist?t=", request["path"])
        self.assertEqual(request["headers"]["Cache-Control"], "no-cache, no-store")
        self.assertEqual(request["headers"]["Pragma"], "no-cache")
        self.assertEqual(request["headers"]["Authorization"], "Bearer fictional-token")

    def test_publish_format_and_retry_transient_500(self):
        q = empty_queue()
        Handler.replies = [(500, {"message": "temporary"}), (200, {"id": "fictional-gist"})]
        with self.env(), patch.object(gist, "_token", return_value="fictional-token"), patch.object(gist.time, "sleep"):
            gist.publish(q)
        self.assertEqual(len(Handler.requests), 2)
        request = Handler.requests[-1]
        self.assertEqual(request["method"], "PATCH")
        payload = json.loads(request["body"])
        self.assertIn(gist.FILENAME, payload["files"])
        self.assertEqual(json.loads(payload["files"][gist.FILENAME]["content"])["schema_version"], 2)
        self.assertEqual(request["headers"]["Authorization"], "Bearer fictional-token")

    def test_fetch_retries_429_then_succeeds(self):
        q = empty_queue()
        Handler.replies = [(429, {"message": "rate limited"}),
                           (200, {"files": {gist.FILENAME: {"content": json.dumps(q)}}})]
        with self.env(), patch.object(gist, "_token", return_value="fictional-token"), patch.object(gist.time, "sleep"):
            self.assertEqual(gist.fetch()["schema_version"], 2)
        self.assertEqual(len(Handler.requests), 2)

    def test_permanent_http_and_invalid_json_fail_without_retry(self):
        Handler.replies = [(404, {"message": "not found"})]
        with self.env(), patch.object(gist, "_token", return_value="fictional-token"):
            with self.assertRaisesRegex(gist.GistTransportError, "HTTP 404"):
                gist.fetch()
        self.assertEqual(len(Handler.requests), 1)

    def test_publish_rejects_inconsistent_queue_before_http(self):
        q = empty_queue()
        item = build_event("Fiction", "2027-01-05 10:00", item_id="ap-cal-mock")
        item["notes"] = "missing ownership data"
        q["calendar_events"] = [item]
        with patch.object(gist, "_request") as request:
            with self.assertRaisesRegex(ValueError, "与记录数据不一致"):
                gist.publish(q)
        request.assert_not_called()
        Handler.requests = []
        Handler.replies = [(200, b"not-json")]
        with self.env(), patch.object(gist, "_token", return_value="fictional-token"):
            with self.assertRaisesRegex(gist.GistTransportError, "不是有效 JSON"):
                gist.fetch()
        self.assertEqual(len(Handler.requests), 1)


if __name__ == "__main__":
    unittest.main()
