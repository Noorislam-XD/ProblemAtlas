# Contributing to ProblemAtlas

The most valuable contributions aren't code — they're **data**.

Every JSON file you add to `data/` makes the dataset more valuable for every founder, researcher, and investor who uses it. Your API key pays for your run. Zero cost to the project.

---

## The fastest way to contribute

```bash
# 1. Fork + clone
git clone https://github.com/your-org/problematics
cd problematics

# 2. Install
pip install -r pipeline/requirements.txt

# 3. Set your key (stays on your machine)
export ANTHROPIC_API_KEY=sk-ant-...
# or: export OPENAI_API_KEY=sk-...

# 4. Run the pipeline on any problem space
python pipeline/run.py \
  --query "solo founder productivity tools" \
  --category productivity \
  --contributor yourgithubname

# 5. Validate (also runs automatically after pipeline)
python pipeline/validate.py data/productivity/solo-founder-productivity-2025-06.json

# 6. Open a PR
git add data/
git commit -m "data: solo founder productivity tools"
git push && gh pr create
```

That's it. GitHub Actions validates the schema automatically. A maintainer reviews and merges.

---

## Contribution types

### 1. Dataset files (highest impact)

Add a new JSON file to `data/<category>/`. Each file = one pipeline run on a problem space.

**Naming:** `data/<category>/<slug>-<YYYY-MM>.json`
- `data/ai/llm-cost-optimization-2025-06.json`
- `data/developer-tools/api-testing-frustrations-2025-07.json`

**Good queries to run:**
- Specific enough to get focused results: `"Python async debugging"` not `"programming"`
- Problem-first: `"frustrations with Stripe integration"` not `"Stripe"`
- Underrepresented categories — health, education, fintech are thin

**With OpenAI:**
```bash
export OPENAI_API_KEY=sk-...
python pipeline/run.py --query "..." --category ai --contributor you --provider openai
```

**With GitHub token** (raises API rate from 60 → 5000 req/hr):
```bash
python pipeline/run.py --query "..." --github-token ghp_...
```

---

### 2. New data sources

The Scout Agent currently pulls from HN, Reddit, and GitHub Issues.
High-value sources to add:

| Source | Why | API |
|--------|-----|-----|
| Product Hunt | Founder-validated problems | public GraphQL |
| Indie Hackers | Builder complaints | scrape |
| App Store reviews | Consumer pain, raw feedback | unofficial API |
| Stack Overflow | Developer pain, tagged by tech | public API |
| G2 / Capterra reviews | Enterprise buyer complaints | scrape |
| Discord servers | Real-time community frustrations | Bot API |

To add one, edit `pipeline/agents/scout_agent.py` and add a fetcher function following the `_hn()` / `_reddit()` / `_github()` pattern. Open a PR titled `[Source] Product Hunt`.

---

### 3. New agents

The pipeline has 9 agents. Good candidates for new ones:

- **Geography Agent** — which regions feel this pain most? (affects TAM estimates)
- **Regulatory Agent** — GDPR, HIPAA, FINRA friction that blocks solutions
- **Pricing Agent** — what are people currently paying, and what's the ceiling?
- **Validation Agent** — scrapes for founders who already tried this and failed/succeeded

To add an agent:
1. Add the function to `pipeline/agents/agents.py`
2. Add a Pydantic model in `pipeline/models/schemas.py`
3. Wire it into `pipeline/run.py`
4. Update the schema in `data/schema.json`

---

### 4. Scoring improvements

The Judge Agent's weights are a starting point, not gospel. If you have domain expertise in a category (healthcare, fintech, dev tools), a PR that improves the scoring prompt for that category is extremely valuable.

Edit the `judge()` function in `pipeline/agents/agents.py`.

---

## Schema

Every file must match `data/schema.json`. Run `python pipeline/validate.py <file>` before opening a PR. GitHub Actions also runs this automatically.

Required fields per opportunity:
- `id`, `title`, `summary`
- `scores` with all 7 dimensions (0–10)
- At least 1 `pain_point` with `title`, `description`, `severity`, `category`

---

## Guidelines

- **Real data over synthesis.** The pipeline tries real sources first. Don't override this.
- **Specific queries over broad ones.** Better signal, better clusters.
- **One query per file.** Don't merge multiple runs into one file.
- **Don't inflate scores.** Honest bear cases make the dataset trustworthy.
- **Your API key, your cost.** The project has no central infrastructure.

---

## PR checklist

- [ ] `python pipeline/validate.py data/...` passes
- [ ] File is in `data/<valid-category>/<slug>-<YYYY-MM>.json`
- [ ] Used real data sources (Scout Agent hit at least one real API)
- [ ] Generated with your own API key
- [ ] PR title: `data: <query>` or `[Source] <name>` or `[Agent] <name>`
