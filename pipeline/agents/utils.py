"""
Shared utilities: robust JSON extraction + retried Claude calls.
"""
import json
import re
from typing import Any
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type


def extract_json(text: str) -> Any:
    """
    Robustly extract JSON from LLM output.
    Handles: raw JSON, ```json fences, ``` fences, prose wrappers.
    """
    text = text.strip()

    # Strip markdown fences
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()

    # Direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Find first valid JSON array or object via bracket matching
    for start_char, end_char in [("[", "]"), ("{", "}")]:
        start = text.find(start_char)
        if start == -1:
            continue
        depth = 0
        in_string = False
        escape_next = False
        for i, ch in enumerate(text[start:], start):
            if escape_next:
                escape_next = False
                continue
            if ch == "\\" and in_string:
                escape_next = True
                continue
            if ch == '"':
                in_string = not in_string
            if not in_string:
                if ch == start_char:
                    depth += 1
                elif ch == end_char:
                    depth -= 1
                    if depth == 0:
                        try:
                            return json.loads(text[start:i+1])
                        except json.JSONDecodeError:
                            break

    raise ValueError(f"No valid JSON found. Preview: {text[:300]}")


def make_claude_json_caller(provider: str = "anthropic", model: str = None):
    """
    Returns a claude_json async function bound to the given provider.
    Supports: anthropic, openai (compatible endpoint).
    """
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=8),
        retry=retry_if_exception_type((ValueError, json.JSONDecodeError)),
        reraise=True,
    )
    async def claude_json(prompt: str, max_tokens: int = 2000) -> Any:
        if provider == "anthropic":
            from anthropic import AsyncAnthropic
            client = AsyncAnthropic()
            _model = model or "claude-sonnet-4-20250514"
            response = await client.messages.create(
                model=_model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            text = response.content[0].text

        elif provider == "openai":
            from openai import AsyncOpenAI
            client = AsyncOpenAI()
            _model = model or "gpt-4o"
            response = await client.chat.completions.create(
                model=_model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            text = response.choices[0].message.content

        else:
            raise ValueError(f"Unknown provider: {provider}")

        return extract_json(text)

    return claude_json
