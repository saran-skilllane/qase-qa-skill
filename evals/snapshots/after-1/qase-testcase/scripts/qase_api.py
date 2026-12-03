"""Minimal Qase API v1 client (standard library only) with retry / rate-limit handling.

Auth: header `Token: <API token>` (see https://developers.qase.io).
Rate limits are per workspace; HTTP 429 carries a Retry-After header.
No third-party package is needed, so the CSV -> API path works on a bare Python 3.8+.
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

DEFAULT_BASE = "https://api.qase.io/v1"


class QaseError(RuntimeError):
    def __init__(self, status: int, message: str, body: Any = None):
        super().__init__(f"HTTP {status}: {message}")
        self.status = status
        self.body = body


def project_code(value: str) -> str:
    """Accept a project code ('MAP') or a project URL ('https://app.qase.io/project/MAP?suite=2')."""
    value = (value or "").strip()
    m = re.search(r"/project/([A-Za-z0-9]+)", value)
    code = m.group(1) if m else value
    if not re.fullmatch(r"[A-Za-z0-9]{2,10}", code):
        raise QaseError(0, f"'{value}' is not a Qase project code or project URL")
    return code.upper()


class QaseClient:
    def __init__(self, token: Optional[str] = None, base_url: Optional[str] = None,
                 max_retries: int = 5, timeout: float = 60.0, sleep=None):
        self.token = token or os.environ.get("QASE_API_TOKEN") or os.environ.get("QASE_TOKEN") or ""
        if not self.token:
            raise QaseError(0, "QASE_API_TOKEN is not set (export it or put it in .env)")
        self.base = (base_url or os.environ.get("QASE_API_BASE") or DEFAULT_BASE).rstrip("/")
        self.max_retries = max_retries
        self.timeout = timeout
        self._sleep = sleep or (lambda s: time.sleep(s))   # looked up late so tests can patch time.sleep

    # -- low level ---------------------------------------------------------
    def request(self, method: str, path: str, *, params: Optional[Dict[str, Any]] = None,
                json_body: Any = None) -> Dict[str, Any]:
        url = f"{self.base}{path}"
        if params:
            url += "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
        data = None if json_body is None else json.dumps(json_body).encode("utf-8")
        headers = {"Token": self.token, "Content-Type": "application/json", "Accept": "application/json"}
        attempt = 0
        while True:
            req = urllib.request.Request(url, data=data, method=method, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    return _loads(resp.read()) or {}
            except urllib.error.HTTPError as exc:
                body_bytes = exc.read()
                if exc.code == 429 or exc.code >= 500:
                    attempt += 1
                    if attempt > self.max_retries:
                        raise QaseError(exc.code, "giving up after retries", _loads(body_bytes)) from exc
                    wait = _retry_after(exc.headers.get("Retry-After"))
                    self._sleep(wait if wait is not None else min(2 ** attempt, 30))
                    continue
                body = _loads(body_bytes)
                raise QaseError(exc.code, _error_text(body, body_bytes), body) from exc
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:   # network hiccup
                attempt += 1
                if attempt > self.max_retries:
                    raise QaseError(0, f"network error: {exc}") from exc
                self._sleep(min(2 ** attempt, 30))

    # -- endpoints ---------------------------------------------------------
    def get_project(self, code: str) -> Dict[str, Any]:
        return self.request("GET", f"/project/{code}")["result"]

    def get_system_fields(self) -> List[Dict[str, Any]]:
        return self.request("GET", "/system_field")["result"]

    def get_custom_fields(self, limit: int = 100) -> List[Dict[str, Any]]:
        return self._paginate("/custom_field", limit=limit)

    def list_suites(self, code: str) -> List[Dict[str, Any]]:
        return self._paginate(f"/suite/{code}", limit=100)

    def create_suite(self, code: str, title: str, parent_id: Optional[int] = None) -> int:
        body: Dict[str, Any] = {"title": title}
        if parent_id:
            body["parent_id"] = parent_id
        return self.request("POST", f"/suite/{code}", json_body=body)["result"]["id"]

    def list_cases(self, code: str, suite_id: Optional[int] = None) -> List[Dict[str, Any]]:
        return self._paginate(f"/case/{code}", limit=100, extra={"suite_id": suite_id})

    def create_case(self, code: str, case: Dict[str, Any]) -> int:
        return self.request("POST", f"/case/{code}", json_body=case)["result"]["id"]

    def update_case(self, code: str, case_id: int, case: Dict[str, Any]) -> None:
        self.request("PATCH", f"/case/{code}/{case_id}", json_body=case)

    def create_cases_bulk(self, code: str, cases: List[Dict[str, Any]]) -> List[int]:
        res = self.request("POST", f"/case/{code}/bulk", json_body={"cases": cases})
        return list(res.get("result", {}).get("ids", []))

    # -- test runs and results ------------------------------------------------
    def list_runs(self, code: str) -> List[Dict[str, Any]]:
        return self._paginate(f"/run/{code}", limit=100)

    def get_run(self, code: str, run_id: int) -> Dict[str, Any]:
        return self.request("GET", f"/run/{code}/{run_id}")["result"]

    def create_run(self, code: str, body: Dict[str, Any]) -> int:
        return self.request("POST", f"/run/{code}", json_body=body)["result"]["id"]

    def list_results(self, code: str, run_id: int) -> List[Dict[str, Any]]:
        return self._paginate(f"/result/{code}", limit=100, extra={"run": run_id})

    def create_result(self, code: str, run_id: int, result: Dict[str, Any]) -> None:
        self.request("POST", f"/result/{code}/{run_id}", json_body=result)

    def create_results_bulk(self, code: str, run_id: int, results: List[Dict[str, Any]]) -> None:
        self.request("POST", f"/result/{code}/{run_id}/bulk", json_body={"results": results})

    # -- helpers -----------------------------------------------------------
    def _paginate(self, path: str, limit: int = 100, extra: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        offset = 0
        while True:
            params = {"limit": limit, "offset": offset, **(extra or {})}
            res = self.request("GET", path, params=params)["result"]
            entities = res.get("entities", [])
            out.extend(entities)
            offset += limit
            if not entities or offset >= res.get("filtered", res.get("total", 0)):
                return out


def _loads(raw: bytes) -> Any:
    try:
        return json.loads(raw.decode("utf-8")) if raw else None
    except ValueError:
        return None


def _retry_after(value: Optional[str]) -> Optional[float]:
    try:
        return float(value) if value else None
    except ValueError:
        return None


def _error_text(body: Any, raw: bytes) -> str:
    if isinstance(body, dict):
        parts = [str(body.get("errorMessage") or body.get("message") or "")]
        fields = body.get("errorFields")
        if fields:
            parts.append(str(fields))
        text = " ".join(p for p in parts if p).strip()
        if text:
            return text
    return (raw or b"error").decode("utf-8", "replace")[:300]
