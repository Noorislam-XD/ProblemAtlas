"""
Validates a contribution JSON file against data/schema.json.
Used by: CLI (run.py) and GitHub Actions (validate.yml).
"""
import json
import sys
from pathlib import Path
from typing import List

ROOT = Path(__file__).parent.parent
SCHEMA_PATH = ROOT / "data" / "schema.json"

VALID_CATEGORIES = {"developer-tools","productivity","ai","fintech","saas","health","education","other"}
VALID_DIRECTIONS = {"rising","stable","declining"}
VALID_POSITIONS = {"dominant","fragmented","absent"}


def validate_file(path: Path) -> List[str]:
    """Returns list of error strings. Empty list = valid."""
    errors = []

    try:
        with open(path) as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        return [f"Invalid JSON: {e}"]
    except FileNotFoundError:
        return [f"File not found: {path}"]

    # meta
    meta = data.get("meta", {})
    if not meta:
        errors.append("Missing 'meta' object")
    else:
        for field in ["query","category","contributor","date","sources","pipeline_version"]:
            if not meta.get(field):
                errors.append(f"meta.{field} is required")
        if meta.get("category") and meta["category"] not in VALID_CATEGORIES:
            errors.append(f"meta.category '{meta['category']}' not in {VALID_CATEGORIES}")
        if meta.get("date") and not __import__("re").match(r"^\d{4}-\d{2}$", meta["date"]):
            errors.append("meta.date must be YYYY-MM format")
        if not isinstance(meta.get("sources", []), list) or not meta.get("sources"):
            errors.append("meta.sources must be a non-empty array")

    # opportunities
    opps = data.get("opportunities", [])
    if not opps:
        errors.append("opportunities array is empty — must have at least 1")

    for i, opp in enumerate(opps):
        prefix = f"opportunities[{i}]"

        for field in ["id","title","summary","scores","pain_points"]:
            if field not in opp:
                errors.append(f"{prefix}.{field} is required")

        scores = opp.get("scores", {})
        for dim in ["final","frequency","severity","market","trend","competition","feasibility"]:
            val = scores.get(dim)
            if val is None:
                errors.append(f"{prefix}.scores.{dim} is required")
            elif not isinstance(val, (int, float)) or not (0 <= val <= 10):
                errors.append(f"{prefix}.scores.{dim} must be a number 0-10, got {val!r}")

        pain_points = opp.get("pain_points", [])
        if not pain_points:
            errors.append(f"{prefix}.pain_points must have at least 1 item")
        for j, pp in enumerate(pain_points):
            pp_prefix = f"{prefix}.pain_points[{j}]"
            for field in ["title","description","severity","category"]:
                if field not in pp:
                    errors.append(f"{pp_prefix}.{field} is required")
            sev = pp.get("severity")
            if sev is not None and not (0 <= sev <= 10):
                errors.append(f"{pp_prefix}.severity must be 0-10")

        trend = opp.get("trend")
        if trend and trend.get("direction") not in VALID_DIRECTIONS | {None}:
            errors.append(f"{prefix}.trend.direction must be rising|stable|declining")

        for comp in opp.get("competitors", []):
            if comp.get("market_position") not in VALID_POSITIONS:
                errors.append(f"{prefix}.competitor '{comp.get('name')}' market_position must be dominant|fragmented|absent")

    return errors


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate.py <path-to-json> [path2] ...")
        sys.exit(1)

    all_errors = {}
    for arg in sys.argv[1:]:
        path = Path(arg)
        errors = validate_file(path)
        if errors:
            all_errors[str(path)] = errors

    if all_errors:
        for path, errors in all_errors.items():
            print(f"\n❌ {path}")
            for e in errors:
                print(f"   - {e}")
        sys.exit(1)
    else:
        print(f"✓ All {len(sys.argv)-1} file(s) valid")
        sys.exit(0)


if __name__ == "__main__":
    main()
