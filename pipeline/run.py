#!/usr/bin/env python3
"""
ProblemAtlas Pipeline CLI
=========================
Run this locally to generate a contribution JSON file.
Your API key stays on your machine. Zero cost to the project.

Usage:
    python run.py --query "python debugging tools" --category developer-tools --contributor yourname

    # With OpenAI instead:
    python run.py --query "..." --provider openai

    # With GitHub token for higher rate limits:
    python run.py --query "..." --github-token ghp_...
"""
import asyncio
import argparse
import json
import re
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from pipeline.agents.utils import make_claude_json_caller
from pipeline.agents import scout_agent
from pipeline.agents.agents import pain, cluster, trend, competitor, market, builder, bear, judge
from pipeline.models.schemas import ContributionFile, ContributionMeta
from pipeline.validate import validate_file

PIPELINE_VERSION = "0.2.0"
CATEGORIES = ["developer-tools","productivity","ai","fintech","saas","health","education","other"]


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:50]


def step(n: int, name: str, emoji: str):
    print(f"\n{emoji} [{n}/9] {name}...")


async def run_pipeline(args) -> ContributionFile:
    provider = args.provider
    model = args.model or None
    claude_json = make_claude_json_caller(provider=provider, model=model)

    print(f"\n{'='*55}")
    print(f"  ProblemAtlas Pipeline v{PIPELINE_VERSION}")
    print(f"  Query    : {args.query}")
    print(f"  Category : {args.category}")
    print(f"  Provider : {provider} {f'({model})' if model else ''}")
    print(f"{'='*55}")

    # 1. Scout
    step(1, "Scout", "🔭")
    posts = await scout_agent.run(args.query, args.github_token or "", claude_json)
    print(f"  → {len(posts)} posts collected")

    # 2. Pain
    step(2, "Pain", "⚡")
    pain_points = await pain(posts, claude_json)
    print(f"  → {len(pain_points)} pain points extracted")

    # 3. Cluster
    step(3, "Cluster", "🔗")
    clusters = await cluster(pain_points, claude_json)
    print(f"  → {len(clusters)} clusters formed")

    # 4-8. Parallel enrichment
    step(4, "Trend + Competitor + Market + Builder + Bear", "⚡")
    trend_map, comp_map, market_map, mvp_map, risk_map = await asyncio.gather(
        trend(clusters, claude_json),
        competitor(clusters, claude_json),
        market(clusters, claude_json),
        builder(clusters, claude_json),
        bear(clusters, claude_json),
    )
    print("  → All enrichment agents complete")

    # 9. Judge (sequential — needs all context per cluster)
    step(9, "Judge", "⚖️")
    opportunities = []
    for cl in clusters:
        cid = cl["id"]
        # Match pain points to this cluster by title
        cl_titles = cl.get("pain_point_titles", [])
        cl_pps = [pp for pp in pain_points if pp.title in cl_titles] or pain_points[:2]

        opp = await judge(
            cl,
            cl_pps,
            trend_map.get(cid),
            comp_map.get(cid, []),
            market_map.get(cid),
            mvp_map.get(cid),
            risk_map.get(cid),
            claude_json,
        )
        opportunities.append(opp)
        print(f"  → {opp.title}: {opp.scores.final:.1f}/10")

    opportunities.sort(key=lambda o: o.scores.final, reverse=True)

    # Build contribution file
    now = datetime.now()
    contribution = ContributionFile(
        meta=ContributionMeta(
            query=args.query,
            category=args.category,
            contributor=args.contributor,
            date=now.strftime("%Y-%m"),
            sources=list(set(p.source for p in posts)),
            pipeline_version=PIPELINE_VERSION,
            post_count=len(posts),
            notes=args.notes or "",
        ),
        opportunities=opportunities,
    )

    return contribution


def main():
    parser = argparse.ArgumentParser(
        description="ProblemAtlas — generate a dataset contribution",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py --query "python debugging frustrations" --category developer-tools --contributor alice
  python run.py --query "remote team collaboration" --category productivity --contributor bob --provider openai
        """
    )
    parser.add_argument("--query",       required=True,  help="Problem space to explore")
    parser.add_argument("--category",    required=True,  choices=CATEGORIES)
    parser.add_argument("--contributor", required=True,  help="Your GitHub username")
    parser.add_argument("--provider",    default="anthropic", choices=["anthropic","openai"])
    parser.add_argument("--model",       default=None,   help="Override model (e.g. gpt-4o)")
    parser.add_argument("--github-token",default="",     help="GitHub token for higher API rate limits")
    parser.add_argument("--notes",       default="",     help="Optional notes about this contribution")
    parser.add_argument("--output",      default=None,   help="Output path (default: data/<category>/<slug>-<date>.json)")
    args = parser.parse_args()

    # Check API key
    if args.provider == "anthropic" and not os.environ.get("ANTHROPIC_API_KEY"):
        print("❌ ANTHROPIC_API_KEY not set. Run: export ANTHROPIC_API_KEY=sk-ant-...")
        sys.exit(1)
    if args.provider == "openai" and not os.environ.get("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not set. Run: export OPENAI_API_KEY=sk-...")
        sys.exit(1)

    # Run
    contribution = asyncio.run(run_pipeline(args))

    # Determine output path
    if args.output:
        out_path = Path(args.output)
    else:
        slug = slugify(args.query)
        date = datetime.now().strftime("%Y-%m")
        out_path = Path(__file__).parent.parent / "data" / args.category / f"{slug}-{date}.json"

    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Serialize
    data = json.loads(contribution.model_dump_json())
    with open(out_path, "w") as f:
        json.dump(data, f, indent=2)

    # Validate before telling user to submit
    errors = validate_file(out_path)
    if errors:
        print(f"\n⚠  Validation warnings:")
        for e in errors:
            print(f"   - {e}")
    else:
        print(f"\n✓ Schema valid")

    print(f"\n{'='*55}")
    print(f"  Output: {out_path.relative_to(Path(__file__).parent.parent)}")
    print(f"  Opportunities: {len(contribution.opportunities)}")
    for opp in contribution.opportunities:
        bar = "█" * int(opp.scores.final) + "░" * (10 - int(opp.scores.final))
        print(f"    {bar} {opp.scores.final:.1f}  {opp.title}")
    print(f"\n  Next: git add . && git commit -m 'data: {args.query}' && open a PR")
    print(f"{'='*55}\n")


if __name__ == "__main__":
    main()
