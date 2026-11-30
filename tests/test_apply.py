from pathlib import Path
from csv_map.apply import apply_map, sniff
from csv_map.presets import list_presets, load_preset, score_preset

EX = Path(__file__).resolve().parents[1] / "examples"


def test_presets_shipped():
    names = list_presets()
    assert {"generic-bank", "generic-sales", "stripe-payments", "paypal-activity", "gumroad-sales"} <= set(names)
    for n in names:
        p = load_preset(n)
        assert p["aliases"] and p["canonical"]


def test_sniff_picks_bank():
    ranked = sniff(EX / "bank.csv")
    assert ranked[0][0] == "generic-bank"
    assert ranked[0][1] >= 6


def test_apply_renames(tmp_path):
    mapping = {"Date": "date", "Narration": "description", "Withdrawal": "debit", "Deposit": "credit", "Balance": "balance"}
    headers, rows, findings = apply_map(EX / "bank.csv", mapping, required=["date"])
    assert not findings
    assert headers[0] == "date"
    assert "description" in headers and "debit" in headers
    assert rows[0]["date"] == "2026-11-02"
