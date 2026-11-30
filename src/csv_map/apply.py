"""Sniff, apply and check CSV header mappings."""
from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass
from pathlib import Path

from .presets import _norm_header, list_presets, load_preset, score_preset


@dataclass(frozen=True)
class Finding:
    level: str
    code: str
    message: str

    def line(self) -> str:
        return f"{self.level}: {self.code}: {self.message}"


def _open(path: Path) -> io.StringIO:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return io.StringIO(data.decode("utf-16"))
    return io.StringIO(data.decode("utf-8-sig"))


def _headers(path: Path) -> tuple[list[str], list[dict]]:
    with _open(path) as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise ValueError(f"{path}: no header row")
        rows = list(reader)
        return list(reader.fieldnames), rows


def load_mapping_file(path: Path) -> dict[str, str]:
    data = json.loads(path.read_text())
    if isinstance(data, dict) and "mapping" in data:
        data = data["mapping"]
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a JSON object of source -> canonical names")
    return {str(k): str(v) for k, v in data.items()}


def sniff(path: Path) -> list[tuple[str, int, dict[str, str], list[str]]]:
    headers, _ = _headers(path)
    ranked = []
    for name in list_presets():
        preset = load_preset(name)
        n, mapping = score_preset(headers, preset)
        missing = [r for r in preset.get("required", []) if r not in mapping.values()]
        ranked.append((name, n, mapping, missing))
    ranked.sort(key=lambda x: (-x[1], x[0]))
    return ranked


def apply_map(path: Path, mapping: dict[str, str], required: list[str] | None = None) -> tuple[list[str], list[dict], list[Finding]]:
    headers, rows = _headers(path)
    findings: list[Finding] = []
    # mapping keys may be original or normalised
    norm_map = {_norm_header(k): v for k, v in mapping.items()}
    new_headers = []
    seen_canon: dict[str, str] = {}
    header_map: dict[str, str] = {}
    for h in headers:
        canon = norm_map.get(_norm_header(h))
        if canon:
            if canon in seen_canon:
                findings.append(Finding("error", "duplicate-canonical", f"both {seen_canon[canon]!r} and {h!r} map to {canon}"))
            seen_canon[canon] = h
            header_map[h] = canon
            if canon not in new_headers:
                new_headers.append(canon)
        else:
            header_map[h] = h
            new_headers.append(h)
    for req in required or []:
        if req not in seen_canon:
            findings.append(Finding("error", "missing-required", f"required column {req!r} was not found"))
    out_rows = []
    for rec in rows:
        item = {}
        for h in headers:
            item[header_map[h]] = rec.get(h, "")
        out_rows.append(item)
    return new_headers, out_rows, findings


def write_csv(path: Path, headers: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=headers, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def check_headers(path: Path, required: list[str], mapping: dict[str, str] | None = None) -> list[Finding]:
    headers, _ = _headers(path)
    if mapping:
        _, _, findings = apply_map(path, mapping, required)
        return findings
    have = {_norm_header(h) for h in headers}
    findings = []
    for req in required:
        if _norm_header(req) not in have:
            findings.append(Finding("error", "missing-required", f"required column {req!r} was not found"))
    return findings
