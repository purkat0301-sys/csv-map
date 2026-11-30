"""Load named column-mapping presets shipped with the package."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

PRESET_DIR = Path(__file__).parent / "presets"


def _norm_header(s: str) -> str:
    return " ".join(s.strip().lower().replace("-", "_").replace("(", " ").replace(")", " ").split()).replace(" ", "_")


@lru_cache(maxsize=None)
def load_preset(name: str) -> dict:
    path = PRESET_DIR / f"{name}.json"
    if not path.is_file():
        known = ", ".join(list_presets())
        raise ValueError(f"unknown preset {name!r}; known: {known}")
    data = json.loads(path.read_text())
    # normalise alias keys and values
    aliases = {}
    for canon, al in data.get("aliases", {}).items():
        aliases[canon] = [_norm_header(x) for x in al]
    data = {**data, "aliases": aliases}
    return data


def list_presets() -> list[str]:
    return sorted(p.stem for p in PRESET_DIR.glob("*.json"))


def score_preset(headers: list[str], preset: dict) -> tuple[int, dict[str, str]]:
    """Return (matched canonical count, mapping original_header -> canonical)."""
    mapping: dict[str, str] = {}
    used = set()
    norm_to_orig = {}
    for h in headers:
        n = _norm_header(h)
        # first wins if two headers normalise the same
        norm_to_orig.setdefault(n, h)
    for canon, al in preset["aliases"].items():
        for a in al:
            if a in norm_to_orig and canon not in used:
                mapping[norm_to_orig[a]] = canon
                used.add(canon)
                break
    return len(used), mapping
