import json

from logtriage.cli import main


def test_summary_as_json(log_file, capsys):
    assert main(["summary", log_file, "--format", "json"]) == 0
    rows = {r["metric"]: r["value"] for r in json.loads(capsys.readouterr().out)}
    assert rows["records"] == 3 and rows["malformed"] == 4


def test_missing_file_exits_1(capsys):
    assert main(["summary", "no_such_file.log"]) == 1
    assert "no such file" in capsys.readouterr().err


def test_top_as_csv(log_file, capsys):
    assert main(["top", log_file, "--format", "csv"]) == 0
    out = capsys.readouterr().out.strip().splitlines()
    assert out == ["component,code,count", "sorter.CV-04,JAM_DETECTED,1"]


def test_report_writes_markdown(log_file, tmp_path):
    out = tmp_path / "r.md"
    assert main(["report", log_file, "--out", str(out)]) == 0
    text = out.read_text()
    assert text.startswith("# Log triage report") and "malformed" in text
