#!/usr/bin/env python3
"""
APIMODELS Region-403 Doctor & Multi-Vendor Router (Zero-Dependency Python 3 Stdlib)

Solves two real-world developer pain points without third-party pip packages:
  1. Direct connectivity & latency verification from regions where OpenAI returns
     `HTTP 403 unsupported_country_region_territory`, Anthropic blocks direct IPs,
     or Google Gemini returns `HTTP 400 User location is not supported for the API use`
     (e.g., Hong Kong / hkg1 serverless edge, CIS / Russia, Macau, MENA, SEA).
  2. One-command config generator for Claude Code (`ANTHROPIC_BASE_URL`), Cursor MCP,
     and OpenAI Codex (`config.toml`), plus an optional <$0.002 live 3-vendor smoke test
     across Claude Sonnet 5.5, GPT-6 Sol, and Gemini 4 Carbon on one prepaid USD key
     (funded via USDT BEP-20/TRC-20, Alipay, or Stripe from $10; $0.20 free on signup).

Usage:
  # Read-only network & catalog check ($0.00 cost, works even before creating a key):
  python3 python/region_403_doctor_and_router.py --check-network

  # Print ready-to-paste Claude Code, Cursor MCP & Codex configs:
  python3 python/region_403_doctor_and_router.py --print-configs

  # Run live 3-vendor smoke test (Claude + GPT-6 + Gemini 4, <$0.002, fits in $0.20 trial):
  APIMODELS_API_KEY="sk_..." python3 python/region_403_doctor_and_router.py --smoke-test
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from typing import Any, Dict, Tuple

GATEWAY_ROOT = os.environ.get("APIMODELS_BASE_ORIGIN", "https://api.apimodels.app").rstrip("/")
OPENAI_BASE = f"{GATEWAY_ROOT}/v1"
MCP_URL = f"{GATEWAY_ROOT}/mcp"


def http_json(
    method: str,
    url: str,
    api_key: str | None = None,
    payload: Dict[str, Any] | None = None,
    timeout: float = 45.0,
) -> Tuple[int, float, Dict[str, Any]]:
    headers = {
        "Accept": "application/json",
        "User-Agent": "apimodels-region-403-doctor/1.0",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    body = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, elapsed_ms, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            parsed = {"raw_error": raw[:400]}
        return exc.code, elapsed_ms, parsed


def check_network(api_key: str | None) -> int:
    print(f"[1/2] Probing GET {OPENAI_BASE}/models (direct HTTPS, no VPN required)...")
    status, ms, data = http_json("GET", f"{OPENAI_BASE}/models", api_key=api_key, timeout=20.0)
    models = data.get("data", []) if isinstance(data, dict) else []
    print(f"      HTTP {status} in {ms:.0f} ms — {len(models)} active models reachable.")
    if status != 200:
        print(f"      Unexpected response: {data}", file=sys.stderr)
        return 1

    if api_key:
        print(f"[2/2] Checking prepaid USD balance via GET {GATEWAY_ROOT}/api/v1/balance ($0.00 read-only)...")
        b_status, b_ms, b_data = http_json("GET", f"{GATEWAY_ROOT}/api/v1/balance", api_key=api_key, timeout=15.0)
        print(f"      HTTP {b_status} in {b_ms:.0f} ms -> {json.dumps(b_data, ensure_ascii=False)}")
    else:
        print("[2/2] APIMODELS_API_KEY not set — skipped balance check (get $0.20 free at https://apimodels.app).")
    return 0


def print_configs(api_key: str | None) -> None:
    sample_key = api_key or "sk_your_apimodels_key"
    claude_cfg = {
        "env": {
            "ANTHROPIC_BASE_URL": GATEWAY_ROOT,
            "ANTHROPIC_AUTH_TOKEN": sample_key,
            "ANTHROPIC_MODEL": "claude-opus-5-5",
        }
    }
    cursor_mcp = {"mcpServers": {"apimodels": {"url": MCP_URL}}}
    codex_toml = (
        'model_provider = "apimodels"\n'
        'model = "gpt-6-sol"\n\n'
        "[model_providers.apimodels]\n"
        'name = "APIMODELS"\n'
        f'base_url = "{OPENAI_BASE}"\n'
        'env_key = "APIMODELS_API_KEY"\n'
        'wire_api = "responses"\n'
    )

    print("=== 1. Claude Code (~/.claude/settings.json) ===")
    print(json.dumps(claude_cfg, indent=2))
    print("\n=== 2. Cursor / Claude Desktop Hosted MCP (~/.cursor/mcp.json) ===")
    print(json.dumps(cursor_mcp, indent=2))
    print("\n=== 3. OpenAI Codex CLI (~/.codex/config.toml) ===")
    print(codex_toml)


def run_smoke_test(api_key: str) -> int:
    print("Running 3-vendor region-free smoke test (<$0.002 total, $0.00 on any failed call):\n")

    # 1. Anthropic native /v1/messages
    s1, ms1, d1 = http_json(
        "POST",
        f"{GATEWAY_ROOT}/v1/messages",
        api_key=api_key,
        payload={
            "model": "claude-sonnet-5-5",
            "max_tokens": 24,
            "messages": [{"role": "user", "content": "Reply with exactly: CLAUDE_OK"}],
        },
    )
    txt1 = ""
    if isinstance(d1.get("content"), list) and d1["content"]:
        txt1 = d1["content"][0].get("text", "").strip()
    print(f"  [Anthropic /v1/messages] claude-sonnet-5-5 -> HTTP {s1} ({ms1:.0f} ms): {txt1 or d1}")

    # 2. OpenAI-compatible /v1/chat/completions (GPT-6 Sol & Gemini 4 Carbon)
    for model_id, token in [("gpt-6-sol", "GPT6_OK"), ("gemini-4-carbon", "GEMINI_OK")]:
        st, ms, dt = http_json(
            "POST",
            f"{OPENAI_BASE}/chat/completions",
            api_key=api_key,
            payload={
                "model": model_id,
                "max_tokens": 24,
                "messages": [{"role": "user", "content": f"Reply with exactly: {token}"}],
            },
        )
        reply = ""
        choices = dt.get("choices") if isinstance(dt, dict) else None
        if isinstance(choices, list) and choices:
            reply = (choices[0].get("message") or {}).get("content", "").strip()
        print(f"  [OpenAI /v1/chat/completions] {model_id} -> HTTP {st} ({ms:.0f} ms): {reply or dt}")

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="APIMODELS Region-403 Doctor & Multi-Vendor Router")
    parser.add_argument("--check-network", action="store_true", help="Probe direct HTTPS reachability & latency ($0.00)")
    parser.add_argument("--print-configs", action="store_true", help="Print Claude Code, Cursor MCP & Codex configs")
    parser.add_argument("--smoke-test", action="store_true", help="Run live Claude + GPT-6 + Gemini 4 smoke test")
    args = parser.parse_args()

    api_key = os.environ.get("APIMODELS_API_KEY")
    if not (args.check_network or args.print_configs or args.smoke_test):
        args.check_network = True
        args.print_configs = True

    rc = 0
    if args.check_network:
        rc = check_network(api_key)
        print()
    if args.print_configs:
        print_configs(api_key)
    if args.smoke_test:
        if not api_key:
            print("Error: set APIMODELS_API_KEY='sk_...' to run --smoke-test.", file=sys.stderr)
            return 2
        print()
        rc = run_smoke_test(api_key) or rc
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
