import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pathlib import Path
from pipeline.agents.utils import extract_json
from pipeline.validate import validate_file


# ── extract_json ──────────────────────────────────────────

def test_plain_array():
    assert extract_json('[{"id": "x"}]')[0]["id"] == "x"

def test_plain_object():
    assert extract_json('{"score": 7.5}')["score"] == 7.5

def test_json_fence():
    assert extract_json('```json\n[{"id":"t"}]\n```')[0]["id"] == "t"

def test_plain_fence():
    assert extract_json('```\n{"k":1}\n```')["k"] == 1

def test_prose_wrapper():
    result = extract_json('Here is the output:\n\n[{"id":"abc","score":8.0}]\n\nDone.')
    assert result[0]["score"] == 8.0

def test_nested():
    result = extract_json('{"clusters":[{"id":"cl_1","size":3}]}')
    assert result["clusters"][0]["size"] == 3

def test_raises_on_no_json():
    import pytest
    with pytest.raises(ValueError):
        extract_json("This is just plain text with no JSON.")


# ── validate_file ─────────────────────────────────────────

def test_seed_file_valid():
    path = Path(__file__).parent.parent / "data/developer-tools/python-debugging-2025-06.json"
    if path.exists():
        errors = validate_file(path)
        assert not errors, f"Seed file has errors: {errors}"

def test_seed_ai_valid():
    path = Path(__file__).parent.parent / "data/ai/agent-observability-2025-06.json"
    if path.exists():
        errors = validate_file(path)
        assert not errors, f"AI seed file has errors: {errors}"

def test_invalid_file_missing_meta():
    import json, tempfile
    bad = {"opportunities": []}
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(bad, f)
        tmp = Path(f.name)
    errors = validate_file(tmp)
    tmp.unlink()
    assert any("meta" in e for e in errors)

def test_invalid_score_out_of_range():
    import json, tempfile
    bad = {
        "meta": {"query": "test", "category": "other", "contributor": "x", "date": "2025-06", "sources": ["hn"], "pipeline_version": "0.2.0"},
        "opportunities": [{
            "id": "opp_1", "title": "Test", "summary": "A summary here",
            "scores": {"final": 15, "frequency": 5, "severity": 5, "market": 5, "trend": 5, "competition": 5, "feasibility": 5},
            "pain_points": [{"title": "pp", "description": "desc", "severity": 5, "category": "ux"}]
        }]
    }
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(bad, f)
        tmp = Path(f.name)
    errors = validate_file(tmp)
    tmp.unlink()
    assert any("final" in e for e in errors)


# ── build_index ───────────────────────────────────────────

def test_build_index_loads():
    from pipeline.build_index import load_all_opportunities
    opps, count, errors = load_all_opportunities()
    assert not errors, f"Build errors: {errors}"
    assert len(opps) >= 2, "Should find at least the 2 seed files"
    assert count >= 2
