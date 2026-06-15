"""
Scout Agent: Fetches real posts from HN, Reddit, GitHub Issues.
Falls back to LLM synthesis only when real data is thin.
"""
import asyncio
import hashlib
import aiohttp
from typing import List
from pipeline.models.schemas import RawPost

MIN_REAL = 6


async def _hn(query: str, session: aiohttp.ClientSession) -> List[RawPost]:
    posts = []
    try:
        url = "https://hn.algolia.com/api/v1/search"
        async with session.get(url, params={"query": query, "tags": "story", "hitsPerPage": 20},
                               timeout=aiohttp.ClientTimeout(total=10)) as r:
            if r.status != 200:
                return posts
            for hit in (await r.json()).get("hits", []):
                posts.append(RawPost(
                    id=f"hn_{hit.get('objectID','')}",
                    source="hackernews",
                    title=hit.get("title", ""),
                    body=hit.get("story_text") or hit.get("comment_text") or "",
                    url=hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}",
                    upvotes=hit.get("points") or 0,
                    comments=hit.get("num_comments") or 0,
                    tags=["hackernews"],
                ))
    except Exception as e:
        print(f"  [scout] HN failed: {e}")
    return posts


async def _reddit(query: str, session: aiohttp.ClientSession) -> List[RawPost]:
    posts = []
    try:
        url = "https://www.reddit.com/search.json"
        headers = {"User-Agent": "ProblemAtlas/0.2 (open-source; github.com/your-org/problematics)"}
        async with session.get(url, params={"q": query, "sort": "top", "t": "year", "limit": 25},
                               headers=headers, timeout=aiohttp.ClientTimeout(total=12)) as r:
            if r.status != 200:
                return posts
            for child in (await r.json()).get("data", {}).get("children", []):
                d = child.get("data", {})
                posts.append(RawPost(
                    id=f"reddit_{d.get('id','')}",
                    source="reddit",
                    title=d.get("title", ""),
                    body=d.get("selftext", "")[:600],
                    url=f"https://reddit.com{d.get('permalink','')}",
                    upvotes=d.get("score", 0),
                    comments=d.get("num_comments", 0),
                    tags=[d.get("subreddit", "")],
                ))
    except Exception as e:
        print(f"  [scout] Reddit failed: {e}")
    return posts


async def _github(query: str, session: aiohttp.ClientSession, token: str = "") -> List[RawPost]:
    posts = []
    try:
        url = "https://api.github.com/search/issues"
        headers = {"Accept": "application/vnd.github+json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        async with session.get(url, params={"q": f"{query} is:issue is:open", "sort": "reactions", "per_page": 20},
                               headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as r:
            if r.status != 200:
                return posts
            for item in (await r.json()).get("items", []):
                posts.append(RawPost(
                    id=f"gh_{item.get('id','')}",
                    source="github_issues",
                    title=item.get("title", ""),
                    body=(item.get("body") or "")[:600],
                    url=item.get("html_url", ""),
                    upvotes=item.get("reactions", {}).get("+1", 0),
                    comments=item.get("comments", 0),
                    tags=[item.get("repository_url", "").split("/")[-1]],
                ))
    except Exception as e:
        print(f"  [scout] GitHub failed: {e}")
    return posts


async def run(query: str, github_token: str = "", claude_json=None) -> List[RawPost]:
    async with aiohttp.ClientSession() as session:
        hn, reddit, github = await asyncio.gather(
            _hn(query, session),
            _reddit(query, session),
            _github(query, session, github_token),
        )

    all_posts = hn + reddit + github

    # Deduplicate by title hash
    seen, deduped = set(), []
    for p in all_posts:
        key = hashlib.md5(p.title.lower().encode()).hexdigest()
        if key not in seen:
            seen.add(key)
            deduped.append(p)

    print(f"  [scout] HN={len(hn)} Reddit={len(reddit)} GitHub={len(github)} → {len(deduped)} unique")

    # Fill gaps with LLM synthesis
    if len(deduped) < MIN_REAL and claude_json:
        needed = MIN_REAL - len(deduped)
        prompt = f"""You are supplementing a REAL dataset for ProblemAtlas.
Real scrapers only found {len(deduped)} posts about: "{query}"

Generate {needed} additional realistic posts filling gaps the scrapers missed.
Return ONLY a JSON array (no markdown):
[{{"id":"synth_1","source":"reddit","title":"...","body":"2-4 sentences","url":"https://reddit.com/r/example/123","upvotes":42,"comments":5,"tags":["tag"]}}]"""
        try:
            data = await claude_json(prompt, max_tokens=1500)
            synth = [RawPost(**item) for item in data]
            print(f"  [scout] Synthesized {len(synth)} gap-filler posts")
            deduped += synth
        except Exception as e:
            print(f"  [scout] Synthesis failed: {e}")

    return deduped
