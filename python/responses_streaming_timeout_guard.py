#!/usr/bin/env python3
"""
Production guard for OpenAI POST /v1/responses:
- Streams SSE chunks to avoid idle proxy timeouts during upstream compute spikes
- Measures TTFT vs total duration
- Explicitly sets reasoning.effort ("none" / "low" / "medium" / "high")
- Falls back cleanly to /v1/chat/completions on retryable timeout/5xx errors
Docs: https://apimodels.app/access/openai-responses-api-slow-timeout-reasoning-effort-fix
"""

import os
import sys
import time
from openai import OpenAI, APITimeoutError, APIStatusError


def call_with_guard(prompt: str, model: str = "gpt-6-luna", effort: str = "none") -> dict:
    api_key = os.environ.get("APIMODELS_API_KEY")
    if not api_key:
        raise SystemExit("Set APIMODELS_API_KEY before running.")

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.apimodels.app/v1",
        timeout=90.0,
        max_retries=2,
    )

    t0 = time.perf_counter()
    ttft = None
    chunks: list[str] = []
    try:
        with client.responses.stream(
            model=model,
            reasoning={"effort": effort},
            input=prompt,
        ) as stream:
            for event in stream:
                if event.type == "response.output_text.delta":
                    if ttft is None:
                        ttft = round(time.perf_counter() - t0, 2)
                    chunks.append(event.delta)
        return {
            "route": "responses-sse",
            "model": model,
            "effort": effort,
            "ttft_s": ttft,
            "total_s": round(time.perf_counter() - t0, 2),
            "text": "".join(chunks),
        }
    except (APITimeoutError, APIStatusError) as exc:
        resp = client.chat.completions.create(
            model=model,
            reasoning_effort=effort,
            messages=[{"role": "user", "content": prompt}],
        )
        return {
            "route": f"chat-completions-fallback ({type(exc).__name__})",
            "model": model,
            "effort": effort,
            "ttft_s": None,
            "total_s": round(time.perf_counter() - t0, 2),
            "text": resp.choices[0].message.content or "",
        }


if __name__ == "__main__":
    prompt = " ".join(sys.argv[1:]) or 'Return a one-line JSON health check: {"status": "ok"}.'
    print(call_with_guard(prompt))
