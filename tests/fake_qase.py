"""A tiny in-process fake of the Qase API used by the tests (stdlib only)."""
from __future__ import annotations

import json
import re
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict, List
from urllib.parse import parse_qs, urlparse


class FakeQase:
    def __init__(self, project: str = "DEMO", cf_shape: str = "list"):
        self.project = project
        self.cf_shape = cf_shape          # how /custom_field returns options: list | jsonstr | unreadable
        self.cf_required = False
        self.suites: List[Dict[str, Any]] = []
        self.cases: List[Dict[str, Any]] = []
        self.requests: List[Dict[str, Any]] = []
        self.rate_limit_first_n = 0       # respond 429 to the first N bulk calls
        self.max_bulk = 10_000            # respond 413 when a bulk is larger than this
        self.reject_title = None          # respond 422 for bulks containing this title
        self.token_seen: List[str] = []
        self.runs: List[Dict[str, Any]] = []
        self.results: List[Dict[str, Any]] = []
        self.reject_results = False       # respond 422 to every result write
        self.reject_all = False           # respond 422 to every case write
        self.lose_post_response: Dict[str, int] = {}   # path suffix -> N: apply the next N POSTs, then answer 502
        self.get_errors = 0               # respond 503 to the next N GETs without doing anything
        self.cf_options = [{"id": 11, "title": "Happy Path"}, {"id": 12, "title": "Failure Scenario"},
                           {"id": 13, "title": "Edge Case"}, {"id": 14, "title": "Exceptional Case"}]
        self._next_suite = 100
        self._next_case = 1000
        self._server: HTTPServer = None   # type: ignore

    def posts(self, suffix: str = "") -> List[Dict[str, Any]]:
        return [r for r in self.requests if r["m"] in ("POST", "PATCH") and r["p"].endswith(suffix)]

    # ---------------------------------------------------------------
    def start(self) -> str:
        fake = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):  # silence
                pass

            def _send(self, status: int, payload: Any, headers: Dict[str, str] = None):
                if self.command == "POST" and status < 300 and fake._take_lost_response(urlparse(self.path).path):
                    status, payload = 502, {"status": False, "errorMessage": "Bad Gateway"}
                body = json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                for k, v in (headers or {}).items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _body(self):
                n = int(self.headers.get("Content-Length", 0))
                return json.loads(self.rfile.read(n) or b"{}")

            def do_GET(self):
                fake.token_seen.append(self.headers.get("Token", ""))
                u = urlparse(self.path)
                path, q = u.path, parse_qs(u.query)
                fake.requests.append({"m": "GET", "p": path})
                if fake.get_errors > 0:
                    fake.get_errors -= 1
                    return self._send(503, {"status": False, "errorMessage": "Service Unavailable"})
                if path == f"/v1/project/{fake.project}":
                    return self._send(200, {"status": True, "result": {"title": "Demo", "code": fake.project}})
                if path == "/v1/system_field":
                    opts = lambda names, start=0: [{"id": start + i, "title": n.title(), "slug": n}
                                                   for i, n in enumerate(names)]
                    return self._send(200, {"status": True, "result": [
                        {"slug": "severity", "options": opts(["undefined", "blocker", "critical", "major", "normal", "minor", "trivial"], 10)},
                        {"slug": "priority", "options": opts(["undefined", "high", "medium", "low"], 20)},
                        {"slug": "type", "options": opts(["other", "functional", "smoke", "regression"], 30)},
                        {"slug": "layer", "options": opts(["unknown", "e2e", "api", "unit"], 40)},
                        {"slug": "status", "options": opts(["actual", "draft", "deprecated"], 50)},
                    ]})
                if path == "/v1/custom_field":
                    val = (fake.cf_options if fake.cf_shape == "list"
                           else json.dumps(fake.cf_options) if fake.cf_shape == "jsonstr" else "garbage")
                    ents = [{"id": 3, "title": "Free text", "type": "string", "value": None},
                            {"id": 4, "title": "Test Case Type", "type": "selectbox", "value": val,
                             "is_required": fake.cf_required}]
                    return self._send(200, {"status": True, "result": {"total": 2, "filtered": 2, "count": 2, "entities": ents}})
                if path == f"/v1/suite/{fake.project}":
                    return self._send(200, {"status": True, "result": {
                        "total": len(fake.suites), "filtered": len(fake.suites),
                        "count": len(fake.suites), "entities": fake.suites}})
                if path == f"/v1/run/{fake.project}":
                    return self._send(200, {"status": True, "result": {
                        "total": len(fake.runs), "filtered": len(fake.runs), "count": len(fake.runs), "entities": fake.runs}})
                if path.startswith(f"/v1/run/{fake.project}/"):
                    rid = int(path.rsplit("/", 1)[1])
                    for r in fake.runs:
                        if r["id"] == rid:
                            return self._send(200, {"status": True, "result": r})
                    return self._send(404, {"status": False, "errorMessage": "run not found"})
                if path == f"/v1/result/{fake.project}":
                    rid = int(q["run"][0]) if "run" in q else None
                    ents = [r for r in fake.results if rid is None or r["run_id"] == rid]
                    return self._send(200, {"status": True, "result": {
                        "total": len(ents), "filtered": len(ents), "count": len(ents), "entities": ents}})
                if path == f"/v1/case/{fake.project}":
                    sid = int(q["suite_id"][0]) if "suite_id" in q else None
                    ents = [c for c in fake.cases if sid is None or c.get("suite_id") == sid]
                    off, lim = int(q.get("offset", ["0"])[0]), int(q.get("limit", ["100"])[0])
                    page = ents[off:off + lim]
                    return self._send(200, {"status": True, "result": {
                        "total": len(ents), "filtered": len(ents), "count": len(page), "entities": page}})
                return self._send(404, {"status": False, "errorMessage": "not found"})

            def do_PATCH(self):
                fake.token_seen.append(self.headers.get("Token", ""))
                path = urlparse(self.path).path
                body = self._body()
                fake.requests.append({"m": "PATCH", "p": path, "b": body})
                prefix = f"/v1/case/{fake.project}/"
                if path.startswith(prefix):
                    cid = int(path[len(prefix):])
                    for c in fake.cases:
                        if c["id"] == cid:
                            c.update(body)
                            return self._send(200, {"status": True, "result": {"id": cid}})
                return self._send(404, {"status": False, "errorMessage": "not found"})

            def do_POST(self):
                fake.token_seen.append(self.headers.get("Token", ""))
                path = urlparse(self.path).path
                body = self._body()
                fake.requests.append({"m": "POST", "p": path, "b": body})
                if path == f"/v1/suite/{fake.project}":
                    fake._next_suite += 1
                    s = {"id": fake._next_suite, "title": body["title"], "parent_id": body.get("parent_id")}
                    fake.suites.append(s)
                    return self._send(200, {"status": True, "result": {"id": s["id"]}})
                if path == f"/v1/run/{fake.project}":
                    run = {"id": 500 + len(fake.runs) + 1, "title": body["title"], "cases": body.get("cases", []), **{
                        k: v for k, v in body.items() if k not in ("title", "cases")}}
                    fake.runs.append(run)
                    return self._send(200, {"status": True, "result": {"id": run["id"]}})
                m = re.fullmatch(rf"/v1/result/{fake.project}/(\d+)(/bulk)?", path)
                if m:
                    rid = int(m.group(1))
                    if not any(r["id"] == rid for r in fake.runs):
                        return self._send(404, {"status": False, "errorMessage": "run not found"})
                    items = body["results"] if m.group(2) else [body]
                    if len(items) > 200:
                        return self._send(413, {"status": False, "errorMessage": "too large"})
                    if fake.reject_results or any(i.get("status") not in ("passed", "failed", "blocked", "skipped", "invalid")
                                                  for i in items):
                        return self._send(422, {"status": False, "errorMessage": "The selected status is invalid."})
                    for i in items:
                        fake.results.append(dict(i, run_id=rid))
                    return self._send(200, {"status": True, "result": {}})
                if path == f"/v1/case/{fake.project}/bulk":
                    if fake.rate_limit_first_n > 0:
                        fake.rate_limit_first_n -= 1
                        return self._send(429, {"status": False}, {"Retry-After": "0"})
                    cases = body["cases"]
                    if fake.reject_all:
                        return self._send(422, {"status": False, "errorMessage": "Validation error", "errorFields": [{"field": "custom_field", "error": "bad value"}]})
                    if len(cases) > fake.max_bulk:
                        return self._send(413, {"status": False, "errorMessage": "too large"})
                    if fake.reject_title and any(c["title"] == fake.reject_title for c in cases):
                        return self._send(422, {"status": False, "errorMessage": "Validation", "errorFields": [{"field": "title"}]})
                    ids = []
                    for c in cases:
                        fake._next_case += 1
                        fake.cases.append(dict(c, id=fake._next_case))
                        ids.append(fake._next_case)
                    return self._send(200, {"status": True, "result": {"ids": ids}})
                if path == f"/v1/case/{fake.project}":
                    if fake.reject_all or (fake.reject_title and body["title"] == fake.reject_title):
                        return self._send(422, {"status": False, "errorMessage": "Validation"})
                    fake._next_case += 1
                    fake.cases.append(dict(body, id=fake._next_case))
                    return self._send(200, {"status": True, "result": {"id": fake._next_case}})
                return self._send(404, {"status": False, "errorMessage": "not found"})

        self._server = HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self._server.server_port}/v1"

    def _take_lost_response(self, path: str) -> bool:
        for suffix, n in self.lose_post_response.items():
            if n > 0 and path.endswith(suffix):
                self.lose_post_response[suffix] = n - 1
                return True
        return False

    def stop(self):
        self._server.shutdown()
        self._server.server_close()
