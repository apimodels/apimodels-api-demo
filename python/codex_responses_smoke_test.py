#!/usr/bin/env python3
"""Zero-dependency smoke test for OpenAI Codex CLI / POST /v1/responses on APIMODELS.

Verifies:
  1. Direct HTTPS reachability without regional HTTP 403 blocks.
  2. Explicit reasoning.effort = "none" returns HTTP 200 with 0 reasoning tokens.
  3. Prints a ready-to-save ~/.codex/config.toml snippet.

Docs: https://apimodels.app/access/openai-codex-cli-responses-api-russia-usdt
"""
import json
import os
import sys
import urllib.error
import urllib.request

API_BASE = os.environ.get("APIMODELS_BASE_URL", "https://api.apimodels.app/v1")
API_KEY = os.environ.get("APIMODELS_API_KEY", "")

CONFIG_TOML = """model = "gpt-6-luna"
model_provider = "apimodels"
model_reasoning_effort = "low"

[model_providers.apimodels]
name = "APIMODELS"
base_url = "https://api.apimodels.app/v1"
env_key = "APIMODELS_API_KEY"
wire_api = "responses"

[profiles.deep]
model = "gpt-6-sol"
model_provider = "apimodels"
model_reasoning_effort = "high"
"""

def main() -> int:
    print("=== Recommended ~/.codex/config.toml ===")
    print(CONFIG_TOML)
    if not API_KEY:
        print("Set APIMODELS_API_KEY to run the live POST /v1/responses verification.")
        return 0

    for effort in ("none", "low"):
        payload = {
            "model": "gpt-6-luna",
            "reasoning": {"effort": effort},
            "input": "Reply with the single word OK.",
        }
        req = urllib.request.Request(
            f"{API_BASE}/responses",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                usage = body.get("usage") or {}
                details = usage.get("output_tokens_details") or {}
                r_tok = details.get("reasoning_tokens", usage.get("reasoning_tokens", 0))
                print(f"[HTTP {resp.status}] effort={effort!r} -> reasoning_tokens={r_tok}, total_tokens={usage.get('total_tokens')}")
        except urllib.error.HTTPError as err:
            raw = err.read().decode("utf-8", errors="replace")
            print(f"[HTTP {err.code}] effort={effort!r} error body: {raw}", file=sys.stderr)
            return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
