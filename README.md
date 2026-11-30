> **Need every bank and marketplace CSV to use the same column names? Start here.**
> csv-map sniffs a file against shipped presets, renames the headers to a canonical set, and can fail a check when a required column is missing. It does not change cell values.

<div align="center">

# csv-map

**Rename CSV headers to a canonical set, with presets you can inspect.**

[![CI](https://github.com/purkat0301-sys/csv-map/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/csv-map/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/sniff.svg" alt="csv-map sniff scoring a made-up bank export against shipped presets, with generic-bank matching six columns" width="900">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

Bank and marketplace exports all mean "date" and "amount", but they call the columns different things (`Narration`, `Created (UTC)`, `Gross`). Downstream tools then each need their own aliases. csv-map is a small, local renaming step, with presets you can read in `src/csv_map/presets/`.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/csv-map

csv-map presets
csv-map sniff statement.csv
csv-map apply statement.csv --preset generic-bank -o statement.canonical.csv
csv-map check statement.canonical.csv --require date,debit,credit
```

You can also pass `--map mapping.json` (a JSON object of source header → canonical name) instead of a preset.

## Shipped presets

| Preset | What the aliases are based on |
|---|---|
| `generic-bank` | Common bank-export names (date, narration, withdrawal/deposit, balance, reference) |
| `generic-sales` | Common sales-export names (date, order, amount, fee, net, sku) |
| `stripe-payments` | Published Stripe payments CSV headers such as `Created (UTC)`, `Amount`, `Fee`, `Net` |
| `paypal-activity` | Published PayPal activity CSV headers such as `Date`, `Name`, `Gross`, `Fee`, `Net` |
| `gumroad-sales` | Published Gumroad sales export headers such as `Purchase Date`, `Amount`, `Product Name` |

The presets only contain column-name aliases, not sample customer data. A match is a guess based on headers, not a guarantee that the file came from that platform.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/csv-map
- run: csv-map check payments.csv --preset generic-bank
```

Exit codes: `0` ok, `1` missing required columns or a mapping conflict, `2` usage or read error.

## Limitations

- Only headers are renamed. Numbers, dates and encodings are left as they are; see [locale-sniff](https://github.com/purkat0301-sys/locale-sniff) and [csv-rescue](https://github.com/purkat0301-sys/csv-rescue).
- Platform presets can go stale when an export format changes. They are aliases, not official SDKs.
- `sniff` picks the preset with the most matching aliases; close runners are printed too. Tested on made-up files.

## Compared with other options

Spreadsheet tools and a few header-mapping UIs exist. csv-map is a zero-dependency CLI with inspectable JSON presets, for CI and for feeding [recon-kit](https://github.com/purkat0301-sys/recon-kit) or [csv-rescue](https://github.com/purkat0301-sys/csv-rescue).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
