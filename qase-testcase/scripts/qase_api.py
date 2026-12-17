"""Minimal Qase API v1 client (standard library only) with retry / rate-limit handling.

Auth: header `Token: <API token>` (see https://developers.qase.io).
Rate limits are per workspace; HTTP 429 carries a Retry-After header.
No third-party package is needed, so the CSV -> API path works on a bare Python 3.8+.
This file is shared by the qase-testcase and qase-create-test-run skills: keep both copies identical.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_BASE = "https://api.qase.io/v1"
IDEMPOTENT_METHODS = {"GET", "HEAD", "PUT", "PATCH", "DELETE"}
LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}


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
        self.base = validate_base_url(base_url or os.environ.get("QASE_API_BASE") or DEFAULT_BASE)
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
                if not may_retry(method, exc.code):
                    raise http_error(method, path, exc.code, body_bytes) from exc
                attempt += 1
                if attempt > self.max_retries:
                    raise QaseError(exc.code, "giving up after retries", _loads(body_bytes)) from exc
                wait = _retry_after(exc.headers.get("Retry-After"))
                self._sleep(wait if wait is not None else min(2 ** attempt, 30))
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:   # network hiccup
                if method not in IDEMPOTENT_METHODS:
                    raise QaseError(0, f"network error: {exc}. {not_resent_note(method, path)}") from exc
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


def validate_base_url(url: str) -> str:
    """The token goes to this host with every request: https only, and a warning for a host that is not
    Qase's. Plain http is accepted only for a local test server."""
    url = url.strip().rstrip("/")
    parts = urllib.parse.urlsplit(url)
    host = (parts.hostname or "").lower()
    if parts.scheme == "http" and host in LOOPBACK_HOSTS:
        return url
    if parts.scheme != "https" or not host:
        raise QaseError(0, f"API base '{url}' must be an https:// URL (the API token is sent with every request)")
    if host != "qase.io" and not host.endswith(".qase.io"):
        print(f"WARNING: API base host '{host}' is not qase.io; the API token will be sent to it", file=sys.stderr)
    return url


def may_retry(method: str, status: int) -> bool:
    """429 means Qase did not process the request, so any method is sent again. A 5xx may arrive after
    Qase already applied the change, so only idempotent methods are repeated: sending a POST twice
    would create a second run, suite, case or result."""
    if status == 429:
        return True
    return status >= 500 and method in IDEMPOTENT_METHODS


def not_resent_note(method: str, path: str) -> str:
    return (f"{method} {path} was not sent again because Qase may have applied it already; "
            f"check Qase (re-run with --check) before sending it again")


def http_error(method: str, path: str, status: int, raw: bytes) -> QaseError:
    body = _loads(raw)
    text = _error_text(body, raw)
    if status >= 500:
        text = f"{text}. {not_resent_note(method, path)}"
    return QaseError(status, text, body)


# --------------------------------------------------------------------------
# .env loader (no dependency on python-dotenv)
# --------------------------------------------------------------------------

def load_dotenv(path: Optional[Path] = None) -> None:
    """Load KEY=VALUE lines of a .env file (default ./.env) without overriding variables already set."""
    p = Path(path) if path else Path.cwd() / ".env"
    if not p.is_file():
        return
    for line in p.read_text(encoding="utf-8-sig").splitlines():
        pair = parse_dotenv_line(line)
        if pair:
            os.environ.setdefault(*pair)


def parse_dotenv_line(line: str) -> Optional[Tuple[str, str]]:
    """Accepts `KEY=VALUE`, `export KEY=VALUE`, quoted values, and ` # comment` after an unquoted value."""
    text = line.strip()
    if text.startswith("export "):
        text = text[len("export "):].lstrip()
    if not text or text.startswith("#") or "=" not in text:
        return None
    key, value = (part.strip() for part in text.split("=", 1))
    if not key:
        return None
    return key, dotenv_value(value)


def dotenv_value(value: str) -> str:
    if value[:1] in ('"', "'"):
        end = value.find(value[0], 1)
        return value[1:end] if end > 0 else value[1:]
    return re.split(r"\s#", value, maxsplit=1)[0].rstrip()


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
