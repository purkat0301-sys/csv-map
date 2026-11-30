import json
from pathlib import Path
from csv_map.cli import main

EX = Path(__file__).resolve().parents[1] / "examples"


def test_presets(capsys):
    assert main(["presets"]) == 0
    assert "generic-bank" in capsys.readouterr().out


def test_sniff(capsys):
    assert main(["sniff", str(EX / "bank.csv")]) == 0
    assert "generic-bank" in capsys.readouterr().out


def test_apply_and_check(tmp_path, capsys):
    out = tmp_path / "out.csv"
    assert main(["apply", str(EX / "bank.csv"), "--preset", "generic-bank", "-o", str(out)]) == 0
    text = out.read_text()
    assert "date," in text.splitlines()[0] or text.splitlines()[0].startswith("date")
    assert main(["check", str(out), "--require", "date,debit"]) == 0


def test_check_missing():
    assert main(["check", str(EX / "bank.csv"), "--require", "does_not_exist"]) == 1


def test_apply_missing_required(tmp_path):
    out = tmp_path / "out.csv"
    assert main(["apply", str(EX / "bank.csv"), "--preset", "generic-bank", "--require", "does_not_exist", "-o", str(out)]) == 1
    assert not out.exists()


def test_missing_file():
    assert main(["sniff", "/no/file.csv"]) == 2
