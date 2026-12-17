"""End-to-end tests for the qase-testcase scripts. Run:  python -m pytest -q"""
from __future__ import annotations

import csv
import io
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qase-testcase" / "scripts"))
sys.path.insert(0, str(Path(__file__).parent))

import convert_to_qase as conv  # noqa: E402
import import_to_qase as imp  # noqa: E402
import qase_common as qc  # noqa: E402
from fake_qase import FakeQase  # noqa: E402
from qase_api import QaseClient, QaseError, load_dotenv, parse_dotenv_line  # noqa: E402

SAMPLE = ROOT / "examples" / "sample_testcases.xlsx"


# ---------------------------------------------------------------- helpers
@pytest.fixture()
def converted(tmp_path):
    assert conv.main([str(SAMPLE), "--out-dir", str(tmp_path)]) == 0
    return tmp_path


@pytest.fixture()
def fake(monkeypatch):
    f = FakeQase()
    base = f.start()
    monkeypatch.setenv("QASE_API_TOKEN", "test-token")
    monkeypatch.setenv("QASE_API_BASE", base)
    monkeypatch.setattr("time.sleep", lambda *_: None)
    yield f
    f.stop()


FLAT = ROOT / "examples" / "flat_cases"


def run_import(tmp_path, *extra, source=None):
    """Import the converted sample sheet (json) by default; pass source=FLAT for the CSV folder."""
    src = source or (tmp_path / "qase-cases.json")
    return imp.main([str(src), "--project", "DEMO", "--report", str(tmp_path / "report.json"), *extra])


# ---------------------------------------------------------------- parsing
def test_numbered_list_variants():
    assert qc.parse_numbered_list("1. a\n2) b\nStep 3: c") == ["a", "b", "c"]
    assert qc.parse_numbered_list("open page\nclick ok") == ["open page", "click ok"]
    assert qc.parse_numbered_list("1. first\n   wrapped\n2. second") == ["first\nwrapped", "second"]
    assert qc.parse_numbered_list(None) == []


def test_pair_steps_rules():
    steps, w = qc.pair_steps(["a", "b", "c"], ["only result"], ["only data"])
    assert steps[-1]["expected_result"] == "only result" and steps[0]["data"] == "only data"
    assert not w
    steps, w = qc.pair_steps(["a", "b"], ["r1", "r2", "r3"], [])
    assert steps[1]["expected_result"] == "r2\nr3" and w


def test_enum_normalisation():
    assert qc.normalize_enum("priority", "P1") == "high"
    assert qc.normalize_enum("severity", "สูง") == "major"
    assert qc.normalize_enum("automation", "Manual") == "is-not-automated"
    assert qc.normalize_enum("priority", "whatever") is None
    assert qc.normalize_enum("priority", "urgent!!", {"urgent!!": "high"}) == "high"


# ---------------------------------------------------------------- converter
def test_converter_sample_sheet(converted):
    data = json.loads((converted / "qase-cases.json").read_text(encoding="utf-8"))
    cases = {c["source_id"]: c for c in data["cases"]}
    assert len(cases) == 4
    assert cases["TC-001"]["suite_path"] == ["Authentication", "Login"]
    assert cases["TC-002"]["suite_path"] == ["Authentication", "Login"]      # forward-filled module
    assert cases["TC-001"]["priority"] == "high" and cases["TC-002"]["priority"] == "medium"  # P2
    assert len(cases["TC-003"]["steps"]) == 3                                  # step-rows layout
    assert cases["TC-003"]["steps"][2]["expected_result"].startswith("Password is changed")
    assert cases["TC-002"]["steps"][2]["expected_result"].startswith("Error message")  # single expected -> last
    assert cases["TC-001"]["steps"][0]["data"] == "email: qa@example.com"            # single data -> first
    report = json.loads((converted / "conversion-report.json").read_text(encoding="utf-8"))
    assert report["header_row"] == 3 and report["cases"] == 4


def test_converter_csv_with_thai_headers_and_mapping(tmp_path):
    src = tmp_path / "th.csv"
    src.write_text("ชื่อเทสเคส,ขั้นตอน,ผลที่คาดหวัง,ความสำคัญ,Execution Status\n"
                   'เข้าสู่ระบบสำเร็จ,"1. เปิดหน้า login\n2. กรอกข้อมูล","1. เห็นฟอร์ม\n2. เข้าระบบได้",สูง,Pass\n',
                   encoding="utf-8")
    out = tmp_path / "o"
    assert conv.main([str(src), "--out-dir", str(out)]) == 0
    case = json.loads((out / "qase-cases.json").read_text(encoding="utf-8"))["cases"][0]
    assert case["title"] == "เข้าสู่ระบบสำเร็จ" and case["priority"] == "high"
    assert len(case["steps"]) == 2 and case["status"] is None       # 'Execution Status' is never a Qase status
    rep = json.loads((out / "conversion-report.json").read_text(encoding="utf-8"))
    assert "Execution Status" in rep["unmapped_columns"]


def test_converter_mapping_override_and_defaults(tmp_path):
    src = tmp_path / "x.csv"
    src.write_text("Row,Scenario Name,Do This,Should See\n1,Pay,click pay,receipt\n", encoding="utf-8")
    m = tmp_path / "m.json"
    m.write_text(json.dumps({"columns": {"title": "Scenario Name", "steps": "Do This", "expected": "Should See"},
                             "defaults": {"type": "regression", "status": "actual"}}), encoding="utf-8")
    assert conv.main([str(src), "--mapping", str(m), "--out-dir", str(tmp_path / "o")]) == 0
    c = json.loads((tmp_path / "o" / "qase-cases.json").read_text(encoding="utf-8"))["cases"][0]
    assert c["type"] == "regression" and c["status"] == "actual" and c["steps"][0]["expected_result"] == "receipt"


def test_long_title_truncated(tmp_path):
    src = tmp_path / "x.csv"
    src.write_text("Title,Steps\n" + "T" * 300 + ",do it\n", encoding="utf-8")
    assert conv.main([str(src), "--out-dir", str(tmp_path / "o")]) == 0
    c = json.loads((tmp_path / "o" / "qase-cases.json").read_text(encoding="utf-8"))["cases"][0]
    assert len(c["title"]) <= 255 and c["description"].startswith("T" * 300)


def test_csv_round_trip(converted):
    cases, warnings = qc.read_qase_csv(converted / "qase-import.csv")
    original = json.loads((converted / "qase-cases.json").read_text(encoding="utf-8"))["cases"]
    assert [c["title"] for c in cases] == [c["title"] for c in original]
    assert [c["suite_path"] for c in cases] == [c["suite_path"] for c in original]
    assert [[s["action"] for s in c["steps"]] for c in cases] == [[s["action"] for s in c["steps"]] for c in original]
    assert cases[0]["priority"] == "high" and cases[0]["tags"] == ["login", "smoke"]


def test_header_from_template(tmp_path, converted):
    tpl = tmp_path / "tpl.csv"
    tpl.write_text("v2.id,title,steps_actions,steps_results,suite,suite_id,suite_parent_id,suite_without_cases,extra\n",
                   encoding="utf-8")
    out = tmp_path / "o2"
    assert conv.main([str(SAMPLE), "--out-dir", str(out), "--header-from", str(tpl)]) == 0
    first = next(csv.reader(io.StringIO((out / "qase-import.csv").read_text(encoding="utf-8"))))
    assert first == ["v2.id", "title", "steps_actions", "steps_results", "suite", "suite_id",
                     "suite_parent_id", "suite_without_cases", "extra"]


# ---------------------------------------------------------------- parsing of the flat CSV format
def test_flat_csv_numbering_placeholders_and_suites():
    cases, warnings = qc.read_qase_csv(FLAT / "01_login.csv")
    assert not warnings
    c = cases[1]
    assert c["suite_path"] == ["WEB", "Login"] and c["custom_field"] == {"4": "Failure Scenario"}
    assert [s["action"] for s in c["steps"]] == ["Open the login page", "Enter a wrong password", "Click Login"]
    assert [s["expected_result"] for s in c["steps"]] == ["Error message is shown", "", ""]   # '-' is not content
    assert cases[3]["custom_field"] == {"4": ""}                                           # empty cell kept as empty


def test_legacy_pipe_suite_is_split(tmp_path):
    f = tmp_path / "x.csv"
    f.write_text("id,title,suite\nT1,A case,MICA1|User Management (x / y)\n", encoding="utf-8")
    cases, _ = qc.read_qase_csv(f)
    assert cases[0]["suite_path"] == ["MICA1", "User Management (x / y)"]


def test_converter_cf_and_sub_suite_columns(tmp_path):
    src = tmp_path / "s.csv"
    src.write_text("Title,Steps,Suite,Sub Suite,cf_4\nA,do it,WEB,Login,Edge Case\nB,do it too,,,\n", encoding="utf-8")
    assert conv.main([str(src), "--out-dir", str(tmp_path / "o")]) == 0
    cs = json.loads((tmp_path / "o" / "qase-cases.json").read_text(encoding="utf-8"))["cases"]
    assert cs[0]["suite_path"] == ["WEB", "Login"] and cs[0]["custom_field"] == {"4": "Edge Case"}
    assert cs[1]["suite_path"] == ["WEB", "Login"] and cs[1]["custom_field"] == {"4": ""}   # filled down


# ---------------------------------------------------------------- importer
def test_project_url_is_accepted():
    from qase_api import project_code
    assert project_code("https://app.qase.io/project/MAP?suite=2") == "MAP"
    assert project_code("map") == "MAP"
    with pytest.raises(Exception):
        project_code("https://example.com/nothing")


def test_dry_run_needs_no_token_and_writes_nothing(monkeypatch, capsys, tmp_path):
    monkeypatch.delenv("QASE_API_TOKEN", raising=False)
    monkeypatch.delenv("QASE_TOKEN", raising=False)
    assert run_import(tmp_path, source=FLAT) == 0
    out = capsys.readouterr().out
    assert "[DRY-RUN] 3 file(s), 7 cases" in out and "Nothing was written" in out
    assert "WEB > Login" in out and "<option id of 'Happy Path'>" in out


def test_apply_folder_creates_suites_cases_and_cf4(fake, tmp_path):
    assert run_import(tmp_path, "--apply", source=FLAT) == 0
    by_title = lambda t: [c for c in fake.cases if c["title"] == t][0]
    titles = {s["title"]: s for s in fake.suites}
    assert set(titles) == {"WEB", "Login", "Profile", "API", "Reports"}
    assert titles["Login"]["parent_id"] == titles["WEB"]["id"]                 # sub_suite is a child folder
    assert titles["Reports"]["parent_id"] == titles["API"]["id"]
    c1 = by_title("Login with valid credentials")
    assert c1["suite_id"] == titles["Login"]["id"]
    assert c1["custom_field"] == {"4": "11"}                                   # label -> option id of this project
    assert by_title("Login with wrong password")["custom_field"] == {"4": "12"}
    assert by_title("Upload a profile photo")["custom_field"] == {"4": "14"}
    assert c1["description"].startswith("Original ID: TC_001")
    assert c1["steps"][0] == {"action": "Open the login page", "position": 1, "expected_result": "Login form is shown"}
    assert "expected_result" not in by_title("Login with wrong password")["steps"][1]      # '-' placeholder dropped
    assert c1["automation"] == 0 and c1["isManual"] == 1 and c1["isToBeAutomated"] == 0 and c1["type"] == 31 and c1["layer"] == 41
    assert "status" not in c1                                                  # status is opt-in
    assert len(fake.cases) == 7 and set(fake.token_seen) == {"test-token"}


def test_automation_status_is_sent_as_ismanual_integers(fake, tmp_path):
    sheet = tmp_path / "automation.csv"
    with sheet.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "title", "suite", "automation", "steps_actions", "steps_result"])
        for n, auto in enumerate(["automated", "to be automated", "manual"], 1):
            w.writerow([f"AU_{n}", f"Automation {auto}", "WEB", auto, "1. Open", "1. Shown"])
    assert run_import(tmp_path, "--apply", "--on-duplicate", "skip", source=sheet) == 0
    sent = {c["title"]: (c["automation"], c["isManual"], c["isToBeAutomated"]) for c in fake.cases}
    assert sent == {"Automation automated": (2, 0, 0),
                    "Automation to be automated": (1, 1, 1),
                    "Automation manual": (0, 1, 0)}


def test_empty_cf4_is_omitted_by_default_and_cf_empty_fills_it(fake, tmp_path):
    assert run_import(tmp_path, "--apply", source=FLAT / "01_login.csv") == 0
    empty = [c for c in fake.cases if c["description"].startswith("Original ID: TC_004")][0]
    assert "custom_field" not in empty                                         # shows as "Empty value" in Qase
    fake.cases.clear(); fake.suites.clear()
    assert run_import(tmp_path, "--apply", "--cf-empty", "Edge Case", source=FLAT / "01_login.csv") == 0
    empty = [c for c in fake.cases if c["description"].startswith("Original ID: TC_004")][0]
    assert empty["custom_field"] == {"4": "13"}


def test_cf_labels_are_case_and_space_insensitive(fake, tmp_path):
    f = tmp_path / "x.csv"
    f.write_text("id,title,suite,cf_4\nA,One,S,  happy   PATH \n", encoding="utf-8")
    assert run_import(tmp_path, "--apply", source=f) == 0
    assert fake.cases[0]["custom_field"] == {"4": "11"}


def test_unknown_cf_label_aborts_before_any_write(fake, tmp_path):
    f = tmp_path / "x.csv"
    f.write_text("id,title,suite,cf_4\nA,One,S,Happy Path\nB,Two,S,Negative\nC,Three,S,Happy path!\n", encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        run_import(tmp_path, "--apply", source=f)
    msg = str(e.value)
    assert "2 invalid custom field value" in msg and "Negative" in msg and "Happy path!" in msg
    assert "Happy Path, Failure Scenario, Edge Case, Exceptional Case" in msg
    assert fake.posts() == []                                                  # nothing was created, not even suites


def test_cf_json_string_options_and_unreadable_options(fake, tmp_path):
    fake.cf_shape = "jsonstr"
    assert run_import(tmp_path, "--apply", source=FLAT / "02_profile.csv") == 0
    fake.cf_shape = "unreadable"
    with pytest.raises(SystemExit) as e:
        run_import(tmp_path, "--check", source=FLAT / "02_profile.csv")
    assert "could not read the options" in str(e.value)


def test_required_cf_warning(fake, tmp_path, capsys):
    fake.cf_required = True
    run_import(tmp_path, "--check", source=FLAT / "01_login.csv")
    assert "REQUIRED in Qase" in capsys.readouterr().out


def test_second_run_skips_duplicates(fake, tmp_path, capsys):
    assert run_import(tmp_path, "--apply", source=FLAT) == 0
    n_cases, n_suites = len(fake.cases), len(fake.suites)
    assert run_import(tmp_path, "--apply", "--on-duplicate", "skip", source=FLAT) == 0
    out = capsys.readouterr().out
    assert len(fake.cases) == n_cases and len(fake.suites) == n_suites
    assert "skipped 7" in out or "skip (already in Qase) 7" in out
    assert [r for r in fake.requests if r["m"] == "PATCH"] == []               # skip mode never edits


def test_same_title_different_ids_are_not_duplicates(fake, tmp_path):
    # TC_003 and TC_004 share a title inside one suite; both must be created, and re-running must not add more
    assert run_import(tmp_path, "--apply", source=FLAT / "01_login.csv") == 0
    assert sum(1 for c in fake.cases if c["title"] == "Login with a very long email") == 2
    assert run_import(tmp_path, "--apply", "--on-duplicate", "skip", source=FLAT / "01_login.csv") == 0
    assert sum(1 for c in fake.cases if c["title"] == "Login with a very long email") == 2


def test_update_mode_replaces_values_of_existing_cases(fake, tmp_path, capsys):
    assert run_import(tmp_path, "--apply", source=FLAT / "01_login.csv") == 0
    n = len(fake.cases)
    changed = tmp_path / "changed.csv"
    text = (FLAT / "01_login.csv").read_text(encoding="utf-8")
    text = text.replace("Error message is shown\n2 -\n3 -", "Error message is shown\n2 Account is not locked\n3 -")
    text = text.replace("Failure Scenario", "Edge Case")
    changed.write_text(text, encoding="utf-8")
    assert run_import(tmp_path, "--apply", "--on-duplicate", "replace", source=changed) == 0
    assert len(fake.cases) == n                                                 # nothing new was created
    patches = [r for r in fake.requests if r["m"] == "PATCH"]
    assert len(patches) == 4
    c = [c for c in fake.cases if c["title"] == "Login with wrong password"][0]
    assert c["custom_field"] == {"4": "13"} and c["steps"][1]["expected_result"] == "Account is not locked"
    out = capsys.readouterr().out
    assert "updated 4" in out


def test_skip_mode_keeps_existing_values(fake, tmp_path):
    assert run_import(tmp_path, "--apply", source=FLAT / "01_login.csv") == 0
    changed = tmp_path / "changed.csv"
    changed.write_text((FLAT / "01_login.csv").read_text(encoding="utf-8").replace("Failure Scenario", "Edge Case"),
                       encoding="utf-8")
    assert run_import(tmp_path, "--apply", "--on-duplicate", "skip", source=changed) == 0
    c = [c for c in fake.cases if c["title"] == "Login with wrong password"][0]
    assert c["custom_field"] == {"4": "12"}


def test_status_is_opt_in(fake, tmp_path):
    f = tmp_path / "x.csv"
    f.write_text("id,title,suite,status\nA,One,S,actual\n", encoding="utf-8")
    assert run_import(tmp_path, "--apply", source=f) == 0
    assert "status" not in fake.cases[0]                    # default: workspaces with custom statuses reject ids
    fake.cases.clear()
    assert run_import(tmp_path, "--apply", "--send-status", source=f) == 0
    assert fake.cases[0]["status"] == 50                    # id comes from /system_field, not a hard-coded table


def test_json_input_and_existing_suite_is_reused(converted, fake, tmp_path):
    fake.suites.append({"id": 7, "title": "authentication", "parent_id": None})
    assert run_import(converted, "--apply") == 0
    assert sum(1 for s in fake.suites if s["title"].lower() == "authentication") == 1
    login = next(s for s in fake.suites if s["title"] == "Login")
    assert login["parent_id"] == 7 and len(fake.cases) == 4


def test_parent_suite_id(fake, tmp_path):
    fake.suites.append({"id": 1, "title": "test", "parent_id": None})
    assert run_import(tmp_path, "--apply", "--parent-suite-id", "1", source=FLAT / "02_profile.csv") == 0
    assert next(s for s in fake.suites if s["title"] == "WEB")["parent_id"] == 1


def test_only_filter(fake, tmp_path):
    assert run_import(tmp_path, "--apply", "--only", "03_", source=FLAT) == 0
    assert [c["title"] for c in fake.cases] == ["Export report as PDF"]


def test_rate_limit_retry(fake, tmp_path):
    fake.rate_limit_first_n = 2
    assert run_import(tmp_path, "--apply", source=FLAT / "02_profile.csv") == 0
    assert len(fake.cases) == 2


def test_batch_too_large_is_split(fake, tmp_path):
    fake.max_bulk = 1
    assert run_import(tmp_path, "--apply", "--batch-size", "4", source=FLAT / "01_login.csv") == 0
    assert len(fake.cases) == 4


def test_bad_case_is_isolated_and_retry_imports_only_the_missing_one(fake, tmp_path):
    fake.reject_title = "Login with wrong password"
    assert run_import(tmp_path, "--apply", source=FLAT / "01_login.csv") == 1     # exit code 1 = some failed
    assert len(fake.cases) == 3
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert [f["title"] for f in report["failed"]] == ["Login with wrong password"]
    fake.reject_title = None
    assert run_import(tmp_path, "--apply", "--on-duplicate", "skip", source=FLAT / "01_login.csv") == 0   # missing one created
    assert len(fake.cases) == 4


def test_wrong_project_code_fails_cleanly(fake, tmp_path):
    with pytest.raises(SystemExit) as e:
        imp.main([str(FLAT), "--project", "NOPE", "--apply", "--report", str(tmp_path / "r.json")])
    assert "Cannot open project" in str(e.value)
    assert fake.cases == []


def test_import_from_qase_ui_csv(converted, fake, tmp_path):
    assert run_import(tmp_path, "--apply", source=converted / "qase-import.csv") == 0
    assert len(fake.cases) == 4


def test_repo_contains_no_token_like_strings():
    import re
    token_like = re.compile(r"\b[0-9a-f]{40,}\b")          # Qase tokens are long hex strings
    for p in ROOT.rglob("*"):
        if p.is_file() and ".git" not in p.parts and p.suffix in {".py", ".md", ".json", ".example", ".txt", ".yml", ".csv"}:
            assert not token_like.search(p.read_text(encoding="utf-8", errors="ignore")), p


def test_overlong_title_is_shortened_not_fatal(fake, tmp_path, capsys):
    d = tmp_path / "src"
    d.mkdir()
    long_title = "ตรวจสอบขั้นตอน " + "ยาวมาก " * 60
    (d / "a.csv").write_text(
        "id,title,suite,sub_suite,steps_actions,steps_result\n"
        f"TC_1,\"{long_title}\",WEB,Login,1 open,1 ok\n"
        "TC_2,Short one,WEB,Login,1 open,1 ok\n", encoding="utf-8")
    assert run_import(tmp_path, "--apply", source=d) == 0
    out = capsys.readouterr().out
    assert "shortened" in out
    c = [x for x in fake.cases if x["description"].startswith("Original ID: TC_1\nFull title:")][0]
    assert len(c["title"]) <= 255 and c["title"].endswith("…")
    assert long_title.strip() in c["description"]
    assert len(fake.cases) == 2
    # second run recognises the shortened case as a duplicate
    assert run_import(tmp_path, "--apply", source=d) == 0
    assert len(fake.cases) == 2


def test_systematic_failure_stops_early_and_shows_reason(fake, tmp_path, capsys):
    d = tmp_path / "src"
    d.mkdir()
    for n in ("a", "b"):
        rows = "".join(f"TC_{i},Case {n}{i},WEB,Login,1 open,1 ok\n" for i in range(12))
        (d / f"{n}.csv").write_text("id,title,suite,sub_suite,steps_actions,steps_result\n" + rows, encoding="utf-8")
    fake.reject_all = True
    assert run_import(tmp_path, "--apply", source=d) == 1
    out = capsys.readouterr().out
    assert "STOPPED EARLY" in out and "reason:" in out
    assert "b.csv" not in out.split("STOPPED EARLY")[1]                        # second file was not attempted


def test_on_duplicate_skip_is_default_and_update_is_an_alias(fake, tmp_path):
    assert run_import(tmp_path, "--apply", source=FLAT / "01_login.csv") == 0
    assert run_import(tmp_path, "--apply", source=FLAT / "01_login.csv") == 0
    assert not [r for r in fake.requests if r["m"] == "PATCH"]                  # default skip changes nothing
    assert json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))["on_duplicate"] == "skip"
    assert run_import(tmp_path, "--apply", "--on-duplicate", "replace", source=FLAT / "01_login.csv") == 0
    n_patch = len([r for r in fake.requests if r["m"] == "PATCH"])
    assert n_patch == 4
    assert run_import(tmp_path, "--apply", "--on-duplicate", "update", source=FLAT / "01_login.csv") == 0
    assert len([r for r in fake.requests if r["m"] == "PATCH"]) == 8
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert report["on_duplicate"] == "replace"
    assert len(fake.cases) == 4


def test_map_sheet_ids_to_qase(fake, tmp_path):
    import map_sheet_ids_to_qase as mp
    assert run_import(tmp_path, "--apply", source=FLAT) == 0
    by_title = {c["title"]: c["id"] for c in fake.cases}
    sheet = tmp_path / "results.csv"
    sheet.write_bytes(("﻿" + "Qase suite,TC ID,Test title,Test Status\r\n"
                       "WEB > Login,001,Login with valid credentials,PASSED\r\n"
                       "WEB > Login,TC_099,Totally different and unknown title,FAILED\r\n"
                       "NOPE > Nothing,001,Whatever,PASSED\r\n").encode("utf-8"))
    assert mp.main([str(sheet), "--project", "DEMO"]) == 0                      # dry-run writes nothing
    assert "MAP-" not in sheet.read_text(encoding="utf-8") and not list(tmp_path.glob("*.backup*"))
    assert mp.main([str(sheet), "--project", "DEMO", "--write"]) == 0
    rows = list(csv.reader(io.StringIO(sheet.read_text(encoding="utf-8-sig"), newline="")))
    assert rows[1][1] == f"DEMO-{by_title['Login with valid credentials']}"
    assert rows[2][1] == "TC_099" and rows[3][1] == "001"                       # unmatched rows keep their value
    assert rows[1][3] == "PASSED" and rows[2][3] == "FAILED"
    assert (tmp_path / "results.backup_before_qase_id.csv").exists()
    assert not [r for r in fake.requests if r["m"] in ("POST", "PATCH") and r["p"].startswith("/v1/case")][len(fake.cases):]


def test_map_sheet_ids_handles_titles_shortened_by_qase(fake, tmp_path):
    import map_sheet_ids_to_qase as mp
    d = tmp_path / "src"
    d.mkdir()
    head = "ตรวจสอบเทมเพลต - " + "รายละเอียด " * 25
    t1 = t2 = head * 2 + "A"                                      # identical long titles in two files, ids 012 and 020
    (d / "a.csv").write_text(f"id,title,suite,sub_suite,steps_actions,steps_result\n012,\"{t1}\",WEB,Media,1 x,1 y\n", encoding="utf-8")
    (d / "b.csv").write_text(f"id,title,suite,sub_suite,steps_actions,steps_result\n020,\"{t2}\",WEB,Media,1 x,1 y\n", encoding="utf-8")
    assert run_import(tmp_path, "--apply", source=d) == 0
    ids = {c["description"].splitlines()[0]: c["id"] for c in fake.cases}
    sheet = tmp_path / "r.csv"
    sheet.write_text("Qase suite,TC ID,Test title\nWEB > Media,012," + t1 + "\nWEB > Media,020," + t2 + "\n", encoding="utf-8")
    assert mp.main([str(sheet), "--project", "DEMO", "--write"]) == 0
    got = [r[1] for r in list(csv.reader(io.StringIO(sheet.read_text(encoding="utf-8"), newline="")))[1:]]
    assert got == [f"DEMO-{ids['Original ID: 012']}", f"DEMO-{ids['Original ID: 020']}"]


# ---- packaging (tools/build_skill_zips.py) -------------------------------------------------------
def test_build_skill_zips_layout(tmp_path):
    import importlib.util
    import zipfile

    spec = importlib.util.spec_from_file_location("build_skill_zips", Path(__file__).resolve().parent.parent / "tools" / "build_skill_zips.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # a stray secret / cache inside a skill folder must never be zipped
    skill_dir = Path(__file__).resolve().parent.parent / "qase-testcase"
    assert mod.main(["--out", str(tmp_path)]) == 0
    for name in ("qase-testcase", "qase-create-test-run"):
        names = zipfile.ZipFile(tmp_path / f"{name}.zip").namelist()
        assert f"{name}/SKILL.md" in names
        assert all(n.startswith(f"{name}/") for n in names)
        assert not [n for n in names if "__pycache__" in n or n.endswith(".pyc") or "/.env" in n]
    assert mod.wanted(Path("scripts/.env")) is False and mod.wanted(Path("scripts/x.pyc")) is False
    assert skill_dir.exists()


# ---------------------------------------------------------------- API client safety
def test_lost_bulk_response_is_not_sent_again(fake, tmp_path, capsys):
    fake.lose_post_response["/case/DEMO/bulk"] = 1                             # Qase saved the cases, then 502
    assert run_import(tmp_path, "--apply", source=FLAT / "02_profile.csv") == 1
    assert len(fake.posts("/case/DEMO/bulk")) == 1
    assert len(fake.cases) == 2
    assert "was not sent again" in capsys.readouterr().out
    assert run_import(tmp_path, "--apply", source=FLAT / "02_profile.csv") == 0  # re-run skips what Qase saved
    assert len(fake.cases) == 2


def test_server_error_on_read_is_retried(fake, tmp_path):
    fake.get_errors = 2
    assert run_import(tmp_path, "--check", source=FLAT / "01_login.csv") == 0


def test_base_url_must_be_https_except_a_local_test_server(monkeypatch, capsys):
    monkeypatch.setenv("QASE_API_TOKEN", "test-token")
    with pytest.raises(QaseError, match="https"):
        QaseClient(base_url="http://api.qase.io/v1")
    QaseClient(base_url="http://127.0.0.1:9/v1")
    QaseClient(base_url="https://api.qase.io/v1")
    assert capsys.readouterr().err == ""
    QaseClient(base_url="https://qase.example.com/v1")
    assert "not qase.io" in capsys.readouterr().err


def test_dotenv_line_forms():
    assert parse_dotenv_line("export QASE_API_TOKEN=abc") == ("QASE_API_TOKEN", "abc")
    assert parse_dotenv_line("QASE_PROJECT_CODE=MAP # project") == ("QASE_PROJECT_CODE", "MAP")
    assert parse_dotenv_line('QASE_A="x # kept"  # note') == ("QASE_A", "x # kept")
    assert parse_dotenv_line("QASE_B='y'") == ("QASE_B", "y")
    assert parse_dotenv_line("QASE_C=a#b") == ("QASE_C", "a#b")
    assert parse_dotenv_line("# QASE_D=no") is None
    assert parse_dotenv_line("not a pair") is None


def test_dotenv_never_overrides_the_environment(monkeypatch, tmp_path):
    env = tmp_path / ".env"
    env.write_text("export QASE_PROJECT_CODE=FROMFILE\nQASE_API_BASE=https://api.qase.io/v1 # comment\n",
                   encoding="utf-8")
    monkeypatch.setattr("os.environ", {"QASE_PROJECT_CODE": "FROMENV"})
    load_dotenv(env)
    assert os.environ == {"QASE_PROJECT_CODE": "FROMENV", "QASE_API_BASE": "https://api.qase.io/v1"}
