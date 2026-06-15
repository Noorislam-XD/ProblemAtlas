"""
All pipeline agents except Scout.
Each takes relevant upstream data + a claude_json caller and returns typed output.
"""
import random, string
from typing import List, Optional
from pipeline.models.schemas import (
    RawPost, PainPoint, TrendSignal, CompetitorInfo,
    MarketEstimate, MVPSuggestion, RiskFlag,
    Opportunity, OpportunityScores
)


def _id(n=6):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=n))


# ── Pain ──────────────────────────────────────────────────────

PAIN_SCHEMA = '[{"title":"...","description":"...","category":"tooling","severity":7.5,"frequency":3,"quotes":["quote"],"sources":["reddit"]}]'

async def pain(posts: List[RawPost], claude_json) -> List[PainPoint]:
    posts_text = "\n\n".join([
        f"[{p.id}] ({p.source} +{p.upvotes}) {p.title}\n{p.body}"
        for p in posts[:30]
    ])
    prompt = f"""You are the Pain Agent for ProblemAtlas — an open dataset of startup opportunities.

Extract 5-8 distinct pain points from these real internet posts.
Focus on genuine unmet needs, not surface complaints.

POSTS:
{posts_text}

category: tooling | workflow | cost | ux | integration | performance | support | other
severity: 0-10 (10 = people losing real money/time daily)

Return ONLY a JSON array:
{PAIN_SCHEMA}"""
    data = await claude_json(prompt, max_tokens=3000)
    return [PainPoint(**item) for item in data]


# ── Cluster ───────────────────────────────────────────────────

CLUSTER_SCHEMA = '[{"id":"cl_abc","label":"Cluster Name","pain_point_titles":["pp title 1"],"theme":"One sentence theme"}]'

async def cluster(pain_points: List[PainPoint], claude_json) -> List[dict]:
    pp_text = "\n".join([f"- {pp.title} (severity:{pp.severity}, cat:{pp.category})" for pp in pain_points])
    prompt = f"""You are the Clustering Agent for ProblemAtlas.
Group these pain points into 2-4 opportunity clusters (coherent startup-worthy themes).

PAIN POINTS:
{pp_text}

Return ONLY a JSON array:
{CLUSTER_SCHEMA}"""
    return await claude_json(prompt, max_tokens=1500)


# ── Trend ─────────────────────────────────────────────────────

TREND_SCHEMA = '[{"cluster_id":"cl_id","direction":"rising","momentum_score":7.5,"keywords":["kw1","kw2"]}]'

async def trend(clusters: List[dict], claude_json) -> List[TrendSignal]:
    text = "\n".join([f"[{c['id']}] {c['label']}: {c['theme']}" for c in clusters])
    prompt = f"""You are the Trend Agent for ProblemAtlas.
Assess momentum for each cluster. Is this problem growing? Newly solvable?

CLUSTERS:
{text}

direction: rising | stable | declining

Return ONLY a JSON array:
{TREND_SCHEMA}"""
    data = await claude_json(prompt, max_tokens=1200)
    trends = {}
    for item in data:
        cid = item.pop("cluster_id", None)
        trends[cid] = TrendSignal(**item)
    return trends


# ── Competitor ────────────────────────────────────────────────

COMP_SCHEMA = '{"cl_id":[{"name":"Co","url":"https://co.com","description":"...","weaknesses":["w1"],"market_position":"fragmented"}]}'

async def competitor(clusters: List[dict], claude_json) -> dict:
    text = "\n".join([f"[{c['id']}] {c['label']}: {c['theme']}" for c in clusters])
    prompt = f"""You are the Competitor Agent for ProblemAtlas.
For each cluster, name 2-3 real competing solutions. Be specific about weaknesses.

CLUSTERS:
{text}

market_position: dominant | fragmented | absent

Return a JSON object keyed by cluster_id:
{COMP_SCHEMA}"""
    data = await claude_json(prompt, max_tokens=2000)
    return {cid: [CompetitorInfo(**c) for c in comps] for cid, comps in data.items()}


# ── Market ────────────────────────────────────────────────────

MARKET_SCHEMA = '[{"cluster_id":"cl_id","tam_estimate":"$2B globally","willingness_to_pay":"$49-99/mo","target_segments":["devs"],"revenue_potential":7.5}]'

async def market(clusters: List[dict], claude_json) -> dict:
    text = "\n".join([f"[{c['id']}] {c['label']}: {c['theme']}" for c in clusters])
    prompt = f"""You are the Market Agent for ProblemAtlas.
Estimate market size and revenue potential for each cluster.

CLUSTERS:
{text}

Return ONLY a JSON array:
{MARKET_SCHEMA}"""
    data = await claude_json(prompt, max_tokens=1500)
    return {item["cluster_id"]: MarketEstimate(**{k: v for k, v in item.items() if k != "cluster_id"})
            for item in data}


# ── Builder ───────────────────────────────────────────────────

BUILDER_SCHEMA = '[{"cluster_id":"cl_id","title":"MVP Name","description":"...","core_features":["f1","f2"],"tech_stack":["Python"],"time_to_mvp":"4-6 weeks"}]'

async def builder(clusters: List[dict], claude_json) -> dict:
    text = "\n".join([f"[{c['id']}] {c['label']}: {c['theme']}" for c in clusters])
    prompt = f"""You are the Builder Agent for ProblemAtlas.
Suggest a scrappy, concrete MVP for each cluster.

CLUSTERS:
{text}

Return ONLY a JSON array:
{BUILDER_SCHEMA}"""
    data = await claude_json(prompt, max_tokens=2000)
    return {item["cluster_id"]: MVPSuggestion(**{k: v for k, v in item.items() if k != "cluster_id"})
            for item in data}


# ── Bear ──────────────────────────────────────────────────────

BEAR_SCHEMA = '[{"cluster_id":"cl_id","risks":["risk1","risk2"],"assumptions":["assumption1"],"bear_score":6.0}]'

async def bear(clusters: List[dict], claude_json) -> dict:
    text = "\n".join([f"[{c['id']}] {c['label']}: {c['theme']}" for c in clusters])
    prompt = f"""You are the Bear Agent for ProblemAtlas. You are a skeptic.
Identify real risks and hidden assumptions for each cluster.

CLUSTERS:
{text}

bear_score: 0=minimal risk, 10=likely to fail

Return ONLY a JSON array:
{BEAR_SCHEMA}"""
    data = await claude_json(prompt, max_tokens=1500)
    return {item["cluster_id"]: RiskFlag(**{k: v for k, v in item.items() if k != "cluster_id"})
            for item in data}


# ── Judge ─────────────────────────────────────────────────────

JUDGE_SCHEMA = '{"frequency":7.0,"severity":8.0,"market":6.5,"trend":7.5,"competition":8.0,"feasibility":6.0,"final":7.2,"summary":"2-3 sentence founder-facing summary","category":"developer-tools"}'

async def judge(
    cluster: dict,
    pain_points: List[PainPoint],
    trend_signal: Optional[TrendSignal],
    comps: List[CompetitorInfo],
    market_est: Optional[MarketEstimate],
    mvp_sug: Optional[MVPSuggestion],
    risk: Optional[RiskFlag],
    claude_json,
) -> Opportunity:
    avg_sev = sum(pp.severity for pp in pain_points) / max(len(pain_points), 1)
    context = f"""Cluster: {cluster['label']}
Theme: {cluster['theme']}
Pain points: {[pp.title for pp in pain_points]}
Avg severity: {avg_sev:.1f}/10
Trend: {trend_signal.direction if trend_signal else 'unknown'} (momentum: {trend_signal.momentum_score if trend_signal else 'N/A'})
TAM: {market_est.tam_estimate if market_est else 'unknown'}
Revenue potential: {market_est.revenue_potential if market_est else 'N/A'}/10
Competitors: {[c.name for c in comps]}
Bear score: {risk.bear_score if risk else 'N/A'}/10"""

    prompt = f"""You are the Judge Agent for ProblemAtlas — an open dataset founders use to find what to build.
Score this opportunity. competition_score: HIGH = LOW competition (good).

{context}

Return ONLY this JSON object:
{JUDGE_SCHEMA}"""

    scores = await claude_json(prompt, max_tokens=600)
    opp_id = f"opp_{cluster['id'].replace('cl_','')}"

    return Opportunity(
        id=opp_id,
        title=cluster["label"],
        summary=scores.get("summary", cluster["theme"]),
        category=scores.get("category", "other"),
        scores=OpportunityScores(
            final=float(scores.get("final", 0)),
            frequency=float(scores.get("frequency", 0)),
            severity=float(scores.get("severity", 0)),
            market=float(scores.get("market", 0)),
            trend=float(scores.get("trend", 0)),
            competition=float(scores.get("competition", 0)),
            feasibility=float(scores.get("feasibility", 0)),
        ),
        pain_points=pain_points,
        trend=trend_signal,
        market=market_est,
        competitors=comps,
        mvp=mvp_sug,
        risks=risk,
    )
