"""Tests for the qase-create-test-run skill (against the local fake Qase). Run:  python -m pytest -q"""
from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qase-testcase" / "scripts"))
sys.path.insert(0, str(ROOT / "qase-create-test-run" / "scripts"))
sys.path.insert(0, str(Path(__file__).parent))

import create_test_run as run  # noqa: E402
from qase_api import QaseError  # noqa: E402
import import_to_qase as imp  # noqa: E402
from fake_qase import FakeQase  # noqa: E402

HEAD = ["Qase suite", "TC ID", "Test title", "Test Status", "ผล automate", "Test Result Link", "Result link type",
        "Linked Bug", "Old Test Result", "Note", "Reclassified"]
AUTO = "มีผล automate (Google Drive)"
MANUAL = "ยังไม่มีผล automate (ลิงก์เป็น BetterBugs = ผล manual)"


@pytest.fixture()
def fake(monkeypatch):
    f = FakeQase()
    base = f.start()
    monkeypatch.setenv("QASE_API_TOKEN", "test-token")
    monkeypatch.setenv("QASE_API_BASE", base)
    monkeypatch.setattr("time.sleep", lambda *_: None)
    yield f
    f.stop()


def make_cases(fake, n, prefix="Case "):
    for i in range(1, n + 1):
        fake.cases.append({"id": i, "title": f"{prefix}{i}", "suite_id": 1})


def write_sheet(path, rows):
    out = io.StringIO(newline="")
    w = csv.writer(out, lineterminator="\r\n")
    w.writerow(HEAD)
    for r in rows:
        w.writerow(r + [""] * (len(HEAD) - len(r)))
    path.write_bytes(("﻿" + out.getvalue()).encode("utf-8"))
    return path


def go(tmp_path, sheet, *extra, title="Run 1"):
    args = [str(sheet), "--project", "DEMO", "--report", str(tmp_path / "report.json"), *extra]
    if title and "--run-id" not in extra:
        args += ["--title", title]
    return run.main(args)


def basic_rows():
    return [
        ["WEB > A", "DEMO-1", "Case 1", "PASSED", MANUAL, "https://app.betterbugs.io/session/abc", "BetterBugs",
         "BUG-1 secret", "https://old.example/1", "note text", "reclass text"],
        ["WEB > A", "DEMO-2", "Case 2", "FAILED", AUTO, "https://drive.google.com/file/d/xyz/view", "Google Drive/Docs"],
        ["WEB > B", "DEMO-3", "Case 3", "SKIPPED", "ไม่ชัดเจน (ลิงก์ Jira)", "https://x.atlassian.net/browse/A-1", "Jira"],
        ["WEB > B", "TC_099", "Not imported case", "PASSED", MANUAL, "https://app.betterbugs.io/s/1", "BetterBugs"],
    ]


def test_dry_run_is_offline_and_lists_left_out_rows(monkeypatch, tmp_path, capsys):
    monkeypatch.delenv("QASE_API_TOKEN", raising=False)
    monkeypatch.delenv("QASE_TOKEN", raising=False)
    monkeypatch.chdir(tmp_path)
    sheet = write_sheet(tmp_path / "r.csv", basic_rows())
    assert go(tmp_path, sheet) == 0
    out = capsys.readouterr().out
    assert "sheet rows to send: 3" in out and "left out (no Qase id): 1" in out
    assert "LEFT OUT row 5: TC_099" in out and "Nothing was written" in out


def test_apply_creates_run_with_only_matched_cases_and_posts_results(fake, tmp_path):
    make_cases(fake, 3)
    assert go(tmp_path, write_sheet(tmp_path / "r.csv", basic_rows()), "--apply",
              "--description", "d", "--tag", "regression") == 0
    assert len(fake.runs) == 1
    r = fake.runs[0]
    assert r["title"] == "Run 1" and r["cases"] == [1, 2, 3] and r["tags"] == ["regression"] and r["description"] == "d"
    res = {x["case_id"]: x for x in fake.results}
    assert set(res) == {1, 2, 3}                                                # TC_099 was left out
    assert (res[1]["status"], res[2]["status"], res[3]["status"]) == ("passed", "failed", "skipped")
    assert res[1]["comment"] == "[Test Result](https://app.betterbugs.io/session/abc)"
    assert res[2]["comment"] == "[Test Result](https://drive.google.com/file/d/xyz/view)"
    assert res[3]["comment"] == "[Test Result](https://x.atlassian.net/browse/A-1)"
    blob = json.dumps(fake.results) + json.dumps(fake.runs)
    for ignored in ("BUG-1 secret", "old.example", "note text", "reclass text"):  # ignored columns are never sent
        assert ignored not in blob
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert report["posted"] == 3 and report["left_out"][0]["tc_id"] == "TC_099"
    assert set(fake.token_seen) == {"test-token"}


def test_check_is_read_only(fake, tmp_path):
    make_cases(fake, 3)
    assert go(tmp_path, write_sheet(tmp_path / "r.csv", basic_rows()), "--check") == 0
    assert fake.runs == [] and fake.results == [] and fake.posts() == []


def test_unknown_status_aborts_before_any_write(fake, tmp_path):
    make_cases(fake, 3)
    rows = basic_rows()
    rows[1][3] = "PASS"
    with pytest.raises(SystemExit, match="Test Status 'PASS'"):
        go(tmp_path, write_sheet(tmp_path / "r.csv", rows), "--apply")
    assert fake.runs == [] and fake.posts() == []


def test_ids_of_another_project_or_source_ids_are_left_out(fake, tmp_path, capsys):
    make_cases(fake, 3)
    rows = basic_rows()
    rows[0][1] = "OTHER-1"                                                      # other project
    rows[3][1] = "TC-009"                                                       # looks like PREFIX-n but is a source id
    assert go(tmp_path, write_sheet(tmp_path / "r.csv", rows), "--apply") == 0
    assert sorted(x["case_id"] for x in fake.results) == [2, 3]
    with pytest.raises(SystemExit, match="No rows with a DEMO-<number>"):
        go(tmp_path, write_sheet(tmp_path / "r2.csv", [["WEB", "OTHER-1", "x", "PASSED"]]), "--apply", title="Run 2")


def test_unmapped_sheet_is_refused(fake, tmp_path):
    rows = [["WEB", "001", "Case 1", "PASSED"], ["WEB", "TC_2", "Case 2", "PASSED"]]
    with pytest.raises(SystemExit, match="Map the sheet first"):
        go(tmp_path, write_sheet(tmp_path / "r.csv", rows), "--apply")


def test_duplicate_case_in_sheet_aborts(fake, tmp_path):
    make_cases(fake, 3)
    rows = basic_rows() + [["WEB", "DEMO-1", "Case 1", "PASSED"]]
    with pytest.raises(SystemExit, match="appears twice"):
        go(tmp_path, write_sheet(tmp_path / "r.csv", rows), "--apply")


def test_missing_case_in_qase_aborts_without_creating_a_run(fake, tmp_path):
    make_cases(fake, 2)                                                         # DEMO-3 does not exist
    with pytest.raises(SystemExit, match="DEMO-3 does not exist"):
        go(tmp_path, write_sheet(tmp_path / "r.csv", basic_rows()), "--apply")
    assert fake.runs == [] and fake.results == []


def test_title_mismatch_stops_unless_allowed(fake, tmp_path, capsys):
    make_cases(fake, 3)
    fake.cases[1]["title"] = "Something completely different"
    sheet = write_sheet(tmp_path / "r.csv", basic_rows())
    with pytest.raises(SystemExit, match="mapping may be wrong"):
        go(tmp_path, sheet, "--apply")
    assert fake.runs == []
    assert go(tmp_path, sheet, "--apply", "--allow-title-mismatch") == 0
    assert len(fake.results) == 3


def test_shortened_qase_title_is_not_a_mismatch(fake, tmp_path):
    long_title = "ตรวจสอบเทมเพลต " + "รายละเอียดยาว " * 40
    fake.cases.append({"id": 1, "title": " ".join(long_title.split())[:254] + "…", "suite_id": 1})
    assert go(tmp_path, write_sheet(tmp_path / "r.csv", [["WEB", "DEMO-1", long_title, "PASSED"]]), "--apply") == 0


def test_same_run_title_is_refused_and_run_id_resumes_without_duplicates(fake, tmp_path, capsys):
    make_cases(fake, 3)
    sheet = write_sheet(tmp_path / "r.csv", basic_rows())
    assert go(tmp_path, sheet, "--apply", "--limit", "2") == 0                  # trial: only 2 results
    assert len(fake.results) == 2
    with pytest.raises(SystemExit, match="already exists"):
        go(tmp_path, sheet, "--apply")
    rid = fake.runs[0]["id"]
    assert go(tmp_path, sheet, "--apply", "--run-id", str(rid)) == 0
    assert sorted(x["case_id"] for x in fake.results) == [1, 2, 3]              # only the missing one was added
    assert len(fake.runs) == 1
    assert go(tmp_path, sheet, "--apply", "--run-id", str(rid)) == 0
    assert len(fake.results) == 3                                               # nothing duplicated


def test_limit_trial_sends_only_the_first_rows(fake, tmp_path):
    make_cases(fake, 3)
    assert go(tmp_path, write_sheet(tmp_path / "r.csv", basic_rows()), "--apply", "--limit", "1") == 0
    assert [x["case_id"] for x in fake.results] == [1] and fake.runs[0]["cases"] == [1]


def test_large_sheet_is_sent_in_batches(fake, tmp_path):
    make_cases(fake, 250)
    rows = [["WEB", f"DEMO-{i}", f"Case {i}", "PASSED"] for i in range(1, 251)]
    assert go(tmp_path, write_sheet(tmp_path / "r.csv", rows), "--apply") == 0
    assert len(fake.results) == 250
    assert len([r for r in fake.requests if r["m"] == "POST" and r["p"].endswith("/bulk")]) == 3


def test_systematic_failure_stops_early(fake, tmp_path, capsys):
    make_cases(fake, 30)
    fake.reject_results = True
    rows = [["WEB", f"DEMO-{i}", f"Case {i}", "PASSED"] for i in range(1, 31)]
    assert go(tmp_path, write_sheet(tmp_path / "r.csv", rows), "--apply") == 1
    out = capsys.readouterr().out
    assert "STOPPED EARLY" in out and "reason:" in out and "--run-id" in out


def test_comment_building():
    cell = "https://a.example/1\nhttps://b.example/2 https://a.example/1"
    assert run.build_comment({"Test Result Link": "https://a.example/1"}) == "[Test Result](https://a.example/1)"
    assert run.build_comment({"Test Result Link": cell}) \
        == "[Test Result 1](https://a.example/1)\n\n[Test Result 2](https://b.example/2)"
    assert run.build_comment({"Test Result Link": cell}, "plain") == "Test Result\nhttps://a.example/1\nhttps://b.example/2"
    assert run.build_comment({"Test Result Link": "https://a.example/x_(1)"}) == "[Test Result](https://a.example/x_%281%29)"
    assert run.build_comment({"Test Result Link": ""}) == "Test Result: no link in the sheet."
    assert run.build_comment({"Test Result Link": "Link\nLink 2"}) == "Test Result\nLink Link 2"   # text without a URL is kept


def test_plain_comment_style_option(fake, tmp_path):
    make_cases(fake, 3)
    assert go(tmp_path, write_sheet(tmp_path / "r.csv", basic_rows()), "--apply", "--comment-style", "plain") == 0
    assert {x["case_id"]: x["comment"] for x in fake.results}[1] == "Test Result\nhttps://app.betterbugs.io/session/abc"


def test_qase_api_is_identical_in_both_skills():
    a = (ROOT / "qase-testcase" / "scripts" / "qase_api.py").read_bytes()
    b = (ROOT / "qase-create-test-run" / "scripts" / "qase_api.py").read_bytes()
    assert a == b, "keep the two copies of qase_api.py identical (each skill is exported on its own)"


def test_lost_run_create_response_is_not_sent_again_and_the_title_guard_resumes(fake, tmp_path):
    make_cases(fake, 3)
    sheet = write_sheet(tmp_path / "r.csv", basic_rows())
    fake.lose_post_response["/run/DEMO"] = 1                                   # Qase made the run, then 502
    with pytest.raises(QaseError, match="was not sent again"):
        go(tmp_path, sheet, "--apply")
    assert len(fake.runs) == 1 and not fake.results
    with pytest.raises(SystemExit, match="--run-id 501"):
        go(tmp_path, sheet, "--apply")
    assert go(tmp_path, sheet, "--apply", "--run-id", "501") == 0
    assert len(fake.runs) == 1 and len(fake.results) == 3
