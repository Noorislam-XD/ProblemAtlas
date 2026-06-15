.PHONY: install run validate build-index site test lint clean help

# ── Setup ──────────────────────────────────────────────────

install: ## Install all dependencies
	pip install -r pipeline/requirements.txt
	cd site && npm install
	@echo ""
	@echo "✓ Ready. Set your API key and run:"
	@echo "  export ANTHROPIC_API_KEY=sk-ant-..."
	@echo "  make run QUERY='your problem space' CATEGORY=developer-tools CONTRIBUTOR=yourname"

# ── Run pipeline ───────────────────────────────────────────

run: ## Run pipeline: make run QUERY="..." CATEGORY=ai CONTRIBUTOR=yourname
ifndef QUERY
	$(error QUERY is required. Usage: make run QUERY="python debugging" CATEGORY=developer-tools CONTRIBUTOR=yourname)
endif
	python pipeline/run.py \
		--query "$(QUERY)" \
		--category $(or $(CATEGORY),other) \
		--contributor $(or $(CONTRIBUTOR),anonymous)

# ── Validate ───────────────────────────────────────────────

validate: ## Validate all data files
	@find data -name "*.json" ! -name "schema.json" | xargs python pipeline/validate.py

validate-file: ## Validate one file: make validate-file FILE=data/ai/my-file.json
ifndef FILE
	$(error FILE is required. Usage: make validate-file FILE=data/ai/my-file.json)
endif
	python pipeline/validate.py $(FILE)

# ── Site ───────────────────────────────────────────────────

build-index: ## Build site/public/index.json from all data files
	python pipeline/build_index.py

site: build-index ## Build + preview the GitHub Pages site locally
	cd site && npm run build && npm run preview

site-dev: build-index ## Dev server for the site (live reload)
	cd site && npm run dev

# ── Quality ────────────────────────────────────────────────

test: ## Run tests
	pytest tests/ -v

lint: ## Lint Python
	ruff check pipeline/

format: ## Format Python
	ruff format pipeline/

# ── Misc ───────────────────────────────────────────────────

clean: ## Clean build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete
	rm -rf site/dist site/public/index.json site/public/meta.json site/public/categories.json

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'
