#!/usr/bin/env python3
"""
build_index.py
==============
Reads all JSON files in data/ and builds:
  - site/public/index.json        (full dataset, sorted by score)
  - site/public/categories.json   (category stats)
  - site/public/meta.json         (dataset stats)

Runs automatically in GitHub Actions on every merge to main.
Can also run locally: python pipeline/build_index.py
"""
import json
import sys
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "site" / "public"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_all_opportunities():
    all_opps = []
    file_count = 0
    errors = []

    for json_file in sorted(DATA_DIR.rglob("*.json")):
        if json_file.name == "schema.json":
            continue
        try:
            with open(json_file) as f:
                data = json.load(f)
            meta = data.get("meta", {})
            for opp in data.get("opportunities", []):
                opp["_meta"] = {
                    "query": meta.get("query", ""),
                    "contributor": meta.get("contributor", ""),
                    "date": meta.get("date", ""),
                    "sources": meta.get("sources", []),
                    "file": str(json_file.relative_to(ROOT)),
                }
                all_opps.append(opp)
            file_count += 1
        except Exception as e:
            errors.append(f"{json_file}: {e}")

    return all_opps, file_count, errors


def build():
    print("Building ProblemAtlas site index...")
    all_opps, file_count, errors = load_all_opportunities()

    if errors:
        print("⚠  Errors loading files:")
        for e in errors:
            print(f"   {e}")

    # Sort by final score
    all_opps.sort(key=lambda o: o.get("scores", {}).get("final", 0), reverse=True)

    # Deduplicate by title (keep highest score)
    seen_titles = {}
    deduped = []
    for opp in all_opps:
        title = opp.get("title", "").lower().strip()
        if title not in seen_titles:
            seen_titles[title] = opp
            deduped.append(opp)
        else:
            existing_score = seen_titles[title].get("scores", {}).get("final", 0)
            new_score = opp.get("scores", {}).get("final", 0)
            if new_score > existing_score:
                # Replace with higher-scored version, append score to history
                idx = deduped.index(seen_titles[title])
                opp.setdefault("score_history", [])
                opp["score_history"].append({
                    "score": existing_score,
                    "date": seen_titles[title]["_meta"].get("date",""),
                    "contributor": seen_titles[title]["_meta"].get("contributor",""),
                })
                deduped[idx] = opp
                seen_titles[title] = opp

    # Category stats
    cat_stats = defaultdict(lambda: {"count": 0, "avg_score": 0, "top_opportunity": None})
    for opp in deduped:
        cat = opp.get("category", "other")
        score = opp.get("scores", {}).get("final", 0)
        cat_stats[cat]["count"] += 1
        cat_stats[cat]["avg_score"] += score
        if cat_stats[cat]["top_opportunity"] is None or \
           score > cat_stats[cat]["top_opportunity"].get("scores", {}).get("final", 0):
            cat_stats[cat]["top_opportunity"] = {"title": opp.get("title"), "score": score}

    for cat in cat_stats:
        n = cat_stats[cat]["count"]
        cat_stats[cat]["avg_score"] = round(cat_stats[cat]["avg_score"] / n, 2) if n else 0

    # Meta stats
    contributors = list(set(o["_meta"].get("contributor","") for o in deduped if o.get("_meta")))
    sources = list(set(s for o in deduped for s in o.get("_meta", {}).get("sources", [])))
    meta = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_opportunities": len(deduped),
        "total_files": file_count,
        "total_contributors": len(contributors),
        "contributors": sorted(contributors),
        "sources": sorted(sources),
        "categories": list(cat_stats.keys()),
    }

    # Write outputs
    with open(OUT_DIR / "index.json", "w") as f:
        json.dump(deduped, f, separators=(",", ":"))
    print(f"  ✓ index.json — {len(deduped)} opportunities")

    with open(OUT_DIR / "categories.json", "w") as f:
        json.dump(dict(cat_stats), f, indent=2)
    print(f"  ✓ categories.json — {len(cat_stats)} categories")

    with open(OUT_DIR / "meta.json", "w") as f:
        json.dump(meta, f, indent=2)
    print(f"  ✓ meta.json — {len(contributors)} contributors, {file_count} files")

    print(f"\nDone. {len(deduped)} total opportunities across {file_count} files.")


if __name__ == "__main__":
    build()
