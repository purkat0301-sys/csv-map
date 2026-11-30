"""Command line for csv-map."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .apply import apply_map, check_headers, load_mapping_file, sniff, write_csv
from .presets import list_presets, load_preset


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="csv-map",
        description="Rename CSV columns to a canonical set using presets or a mapping file, and check required headers.",
    )
    p.add_argument("--version", action="version", version=f"csv-map {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    lp = sub.add_parser("presets", help="list shipped presets")
    lp.add_argument("--format", choices=("text", "json"), default="text")

    sn = sub.add_parser("sniff", help="score shipped presets against a file's headers")
    sn.add_argument("file")
    sn.add_argument("--format", choices=("text", "json"), default="text")

    ap = sub.add_parser("apply", help="write a copy with renamed columns")
    ap.add_argument("file")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--preset")
    ap.add_argument("--map", dest="map_file", help="JSON object of source -> canonical names")
    ap.add_argument("--require", default="", help="comma-separated required canonical names")

    ch = sub.add_parser("check", help="exit 1 if required columns are missing")
    ch.add_argument("file")
    ch.add_argument("--preset")
    ch.add_argument("--require", default="", help="comma-separated required names (after mapping if --preset is set)")
    ch.add_argument("--format", choices=("text", "json"), default="text")

    a = p.parse_args(argv)
    try:
        if a.cmd == "presets":
            names = list_presets()
            if a.format == "json":
                json.dump([{"name": n, **{k: v for k, v in load_preset(n).items() if k in {"description", "required", "canonical"}}} for n in names], sys.stdout, indent=2)
                sys.stdout.write("\n")
            else:
                for n in names:
                    pr = load_preset(n)
                    print(f"{n}: {pr.get('description', '')}")
            return 0
        if a.cmd == "sniff":
            ranked = sniff(Path(a.file))
            if a.format == "json":
                json.dump([{"preset": n, "matched": m, "mapping": mp, "missing_required": miss} for n, m, mp, miss in ranked], sys.stdout, indent=2)
                sys.stdout.write("\n")
            else:
                for n, m, mp, miss in ranked:
                    extra = f", missing required: {', '.join(miss)}" if miss else ""
                    print(f"{n}: {m} column(s) matched{extra}")
                    for src, dst in mp.items():
                        print(f"  {src} -> {dst}")
            return 0
        if a.cmd == "apply":
            mapping, required = _mapping_and_required(a)
            headers, rows, findings = apply_map(Path(a.file), mapping, required)
            errors = [f for f in findings if f.level == "error"]
            if errors:
                for f in findings:
                    print(f"error: {f.message}", file=sys.stderr)
                return 1
            write_csv(Path(a.output), headers, rows)
            print(f"wrote {a.output} with {len(headers)} column(s), {len(rows)} row(s)")
            return 0
        # check
        mapping = None
        required = [x.strip() for x in a.require.split(",") if x.strip()]
        if a.preset:
            from .apply import _headers
            from .presets import score_preset
            pr = load_preset(a.preset)
            headers, _ = _headers(Path(a.file))
            _, mapping = score_preset(headers, pr)
            if not required:
                required = list(pr.get("required") or [])
        findings = check_headers(Path(a.file), required, mapping)
        if a.format == "json":
            json.dump({"ok": not findings, "findings": [f.__dict__ for f in findings]}, sys.stdout, indent=2)
            sys.stdout.write("\n")
        else:
            if not findings:
                print("ok")
            else:
                for f in findings:
                    print(f"{f.level}: {f.code}: {f.message}")
        return 1 if findings else 0
    except (OSError, ValueError, UnicodeDecodeError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


def _mapping_and_required(a):
    required = [x.strip() for x in (a.require or "").split(",") if x.strip()]
    if a.map_file and a.preset:
        raise ValueError("use --preset or --map, not both")
    if a.map_file:
        return load_mapping_file(Path(a.map_file)), required
    if a.preset:
        from .apply import _headers
        from .presets import score_preset
        pr = load_preset(a.preset)
        headers, _ = _headers(Path(a.file))
        _, mapping = score_preset(headers, pr)
        if not required:
            required = list(pr.get("required") or [])
        return mapping, required
    raise ValueError("give --preset or --map")
