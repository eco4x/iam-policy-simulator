import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from iam_simulator import webapp


class WebAppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), webapp.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        cls.original_data_file = webapp.DATA_FILE
        cls.tempdir = tempfile.TemporaryDirectory()
        webapp.DATA_FILE = Path(cls.tempdir.name) / "test-state.json"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)
        webapp.DATA_FILE = cls.original_data_file
        cls.tempdir.cleanup()

    def setUp(self):
        webapp.STORE = webapp.seed_store()
        webapp.TICKETS = []
        webapp.DATA_FILE.unlink(missing_ok=True)

    def request(self, path, method="GET", payload=None):
        body = None if payload is None else json.dumps(payload).encode()
        req = Request(self.base + path, data=body, method=method,
                      headers={"Content-Type": "application/json"})
        try:
            with urlopen(req, timeout=3) as response:
                return response.status, json.loads(response.read())
        except HTTPError as exc:
            return exc.code, json.loads(exc.read())

    def test_root_serves_mobile_web_app(self):
        with urlopen(self.base + "/", timeout=3) as response:
            html = response.read().decode()
            self.assertEqual(response.status, 200)
            self.assertIn("Identity Lab", html)
            self.assertEqual(response.headers.get("X-Content-Type-Options"), "nosniff")

    def test_access_check_returns_reason_and_persists_audit(self):
        status, result = self.request("/api/check", "POST", {
            "username": "daniel.k", "permission": "reports:read"})
        self.assertEqual(status, 200)
        self.assertTrue(result["allowed"])
        self.assertEqual(result["matched_role"], "people-analyst")
        self.assertTrue(webapp.DATA_FILE.exists())

    def test_unknown_permission_fails_closed(self):
        status, result = self.request("/api/check", "POST", {
            "username": "daniel.k", "permission": "system:destroy"})
        self.assertEqual(status, 200)
        self.assertFalse(result["allowed"])

    def test_ticket_approval_assigns_requested_role(self):
        status, ticket = self.request("/api/tickets", "POST", {
            "requester": "amara.n", "category": "Account access",
            "subject": "Fictional analyst assignment", "details": "Read-only demo access.",
            "requested_role": "people-analyst"})
        self.assertEqual(status, 201)
        status, result = self.request(f"/api/tickets/{ticket['id']}", "PATCH", {"status": "approved"})
        self.assertEqual(status, 200)
        self.assertIn("people-analyst", webapp.STORE.users["amara.n"]["roles"])
        self.assertEqual(next(t for t in webapp.TICKETS if t["id"] == ticket["id"])["status"], "approved")

    def test_unknown_requester_is_rejected(self):
        status, result = self.request("/api/tickets", "POST", {
            "requester": "not-a-user", "category": "Account support", "subject": "Help"})
        self.assertEqual(status, 400)
        self.assertIn("existing requester", result["error"])

    def test_snapshot_round_trips_validated_state(self):
        webapp.STORE.create_user("persisted.person")
        webapp.persist()
        loaded = webapp.load_store()
        self.assertIn("persisted.person", loaded.users)


if __name__ == "__main__":
    unittest.main()
