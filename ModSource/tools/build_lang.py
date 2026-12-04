"""Merges every tools/lang/<lane>.json into assets/bleachmod/lang/en_us.json.

Run from anywhere:  python ModSource/tools/build_lang.py
Each fragment is a flat JSON object. A key defined in two fragments is an error.
"""
import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
OUT = TOOLS.parent / "src" / "main" / "resources" / "assets" / "bleachmod" / "lang" / "en_us.json"


def main() -> int:
    merged: dict[str, str] = {}
    owner: dict[str, str] = {}
    errors = []
    for fragment in sorted((TOOLS / "lang").glob("*.json")):
        data = json.loads(fragment.read_text(encoding="utf-8"))
        for key, value in data.items():
            if key in merged:
                errors.append(f"{key}: defined in both {owner[key]} and {fragment.name}")
            merged[key] = value
            owner[key] = fragment.name
    if errors:
        print("Duplicate lang keys:\n  " + "\n  ".join(errors))
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(sorted(merged.items())), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(merged)} keys to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
