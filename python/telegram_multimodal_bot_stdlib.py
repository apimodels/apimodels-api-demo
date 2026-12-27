#!/usr/bin/env python3
"""
Zero-Dependency Multimodal Telegram Bot (Claude 5.5 + Nano Banana 3 + Veo 3.1 / Seedance)
Runs on pure Python 3 standard library (`urllib.request`) — zero `pip install`, zero VPN!

Designed for self-hosted VPS deployments in Hong Kong (`ap-east-1`), Russia, Belarus,
Kazakhstan, Armenia, Uzbekistan, or anywhere direct calls to `api.openai.com` /
`api.anthropic.com` fail with `HTTP 403 unsupported_country_region_territory`.

Commands supported out of the box:
  /ask <question>  -> Claude Sonnet 5.5 via POST https://api.apimodels.app/v1/chat/completions
  /img <prompt>    -> Google Nano Banana 3 1K PNG ($0.02, fits in free $0.20 trial)
  /vid <prompt>    -> Google VEO 3.1 Lite 8s 720p MP4 w/ audio ($0.12, fits in free $0.20 trial!)
  /balance         -> Read-only USD credit check ($0.00 cost)

Quick start:
  export TELEGRAM_BOT_TOKEN="123456:ABC-..."   # or pass --dry-run to test API without Telegram
  export APIMODELS_API_KEY="sk_..."            # get $0.20 free at https://apimodels.app/ru
  python3 python/telegram_multimodal_bot_stdlib.py
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from typing import Any, Dict

APIMODELS_ORIGIN = os.environ.get("APIMODELS_BASE_ORIGIN", "https://api.apimodels.app").rstrip("/")


def api_json(method: str, url: str, headers: Dict[str, str], payload: Dict[str, Any] | None = None, timeout: float = 60.0) -> Dict[str, Any]:
    body = None
    req_headers = dict(headers)
    if payload is not None:
        req_headers["Content-Type"] = "application/json"
        body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=req_headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        return json.loads(raw) if raw else {}


def apimodels_headers(api_key: str) -> Dict[str, str]:
    return {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
        "User-Agent": "apimodels-telegram-bot-stdlib/1.0",
    }


def ask_llm(api_key: str, prompt: str, model: str = "claude-sonnet-5-5") -> str:
    res = api_json(
        "POST",
        f"{APIMODELS_ORIGIN}/v1/chat/completions",
        apimodels_headers(api_key),
        payload={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 700,
        },
        timeout=60.0,
    )
    return res["choices"][0]["message"]["content"].strip()


def poll_task(api_key: str, endpoint_path: str, task_id: str, interval: float = 6.0, max_wait: float = 240.0) -> str:
    deadline = time.time() + max_wait
    while time.time() < deadline:
        time.sleep(interval)
        res = api_json("GET", f"{APIMODELS_ORIGIN}{endpoint_path}?task_id={task_id}", apimodels_headers(api_key), timeout=30.0)
        data = res.get("data") or {}
        state = data.get("state")
        if state == "completed":
            urls = data.get("resultUrls") or []
            if urls:
                return urls[0]
            raise RuntimeError(f"Task {task_id} completed without resultUrls: {res}")
        if state == "failed":
            raise RuntimeError(f"Task failed ($0.00 charged): {data.get('failMsg') or res}")
    raise TimeoutError(f"Task {task_id} still running after {max_wait}s")


def generate_image_nb3(api_key: str, prompt: str) -> str:
    created = api_json(
        "POST",
        f"{APIMODELS_ORIGIN}/v1/images/generations",
        apimodels_headers(api_key),
        payload={
            "model": "nano-banana-3",
            "prompt": prompt,
            "resolution": "1K",
            "aspect_ratio": "1:1",
            "output_format": "png",
        },
    )
    data = created.get("data")
    if isinstance(data, list) and data and data[0].get("url"):
        return data[0]["url"]
    task_id = (data or {}).get("taskId")
    if not task_id:
        raise RuntimeError(f"Unexpected image response: {created}")
    return poll_task(api_key, "/v1/images/generations", task_id, interval=4.0, max_wait=120.0)


def generate_video_veo_lite(api_key: str, prompt: str) -> str:
    created = api_json(
        "POST",
        f"{APIMODELS_ORIGIN}/v1/video/generations",
        apimodels_headers(api_key),
        payload={
            "model": "veo-3.1-lite",
            "prompt": prompt,
            "resolution": "720p",
            "aspect_ratio": "16:9",
        },
    )
    task_id = (created.get("data") or {}).get("taskId")
    if not task_id:
        raise RuntimeError(f"Unexpected video response: {created}")
    return poll_task(api_key, "/v1/video/generations", task_id, interval=8.0, max_wait=260.0)


def check_balance(api_key: str) -> str:
    res = api_json("GET", f"{APIMODELS_ORIGIN}/api/v1/balance", apimodels_headers(api_key), timeout=15.0)
    d = res.get("data") or {}
    return f"Spendable balance: ${d.get('spendable', d.get('balance', '?'))} USD (never expires; top up USDT/Alipay/Stripe at https://apimodels.app/console/credits)"


def tg_send(bot_token: str, method: str, payload: Dict[str, Any]) -> None:
    api_json("POST", f"https://api.telegram.org/bot{bot_token}/{method}", {"Accept": "application/json"}, payload=payload, timeout=30.0)


def run_bot_loop(bot_token: str, api_key: str) -> None:
    print("Multimodal Telegram Bot started (long-polling, zero webhook/Cloudflare 403 risk)...")
    offset = 0
    while True:
        try:
            updates = api_json(
                "GET",
                f"https://api.telegram.org/bot{bot_token}/getUpdates?timeout=25&offset={offset}",
                {"Accept": "application/json"},
                timeout=35.0,
            )
            for upd in updates.get("result") or []:
                offset = upd["update_id"] + 1
                msg = upd.get("message") or {}
                chat_id = (msg.get("chat") or {}).get("id")
                text = (msg.get("text") or "").strip()
                if not chat_id or not text:
                    continue

                try:
                    if text.startswith("/balance"):
                        tg_send(bot_token, "sendMessage", {"chat_id": chat_id, "text": check_balance(api_key)})
                    elif text.startswith("/img "):
                        prompt = text[5:].strip()
                        tg_send(bot_token, "sendMessage", {"chat_id": chat_id, "text": "Generating 1K PNG via Nano Banana 3 ($0.02)..."})
                        img_url = generate_image_nb3(api_key, prompt)
                        tg_send(bot_token, "sendPhoto", {"chat_id": chat_id, "photo": img_url, "caption": f"Nano Banana 3: {prompt[:120]}"})
                    elif text.startswith("/vid "):
                        prompt = text[5:].strip()
                        tg_send(bot_token, "sendMessage", {"chat_id": chat_id, "text": "Rendering 8s 720p audio MP4 via Google VEO 3.1 Lite ($0.12)..."})
                        vid_url = generate_video_veo_lite(api_key, prompt)
                        tg_send(bot_token, "sendVideo", {"chat_id": chat_id, "video": vid_url, "caption": f"VEO 3.1 Lite (8s w/ audio): {prompt[:120]}"})
                    else:
                        clean_q = text[5:].strip() if text.startswith("/ask ") else text
                        reply = ask_llm(api_key, clean_q)
                        tg_send(bot_token, "sendMessage", {"chat_id": chat_id, "text": reply[:4000]})
                except urllib.error.HTTPError as he:
                    err_txt = he.read().decode("utf-8", errors="replace")[:300]
                    tg_send(bot_token, "sendMessage", {"chat_id": chat_id, "text": f"API HTTP {he.code}: {err_txt}"})
                except Exception as exc:
                    tg_send(bot_token, "sendMessage", {"chat_id": chat_id, "text": f"Error: {exc}"})
        except KeyboardInterrupt:
            print("\nStopped.")
            return
        except Exception as loop_err:
            print(f"[poll retry] {loop_err}", file=sys.stderr)
            time.sleep(3.0)


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-Dep Multimodal Telegram Bot (Claude 5.5 + Nano Banana 3 + VEO 3.1 Lite)")
    parser.add_argument("--dry-run", action="store_true", help="Verify balance & endpoint config without starting Telegram polling")
    args = parser.parse_args()

    api_key = os.environ.get("APIMODELS_API_KEY", "").strip()
    if args.dry_run:
        print(f"Gateway: {APIMODELS_ORIGIN}/v1 (direct HTTPS, zero 403 unsupported_country_region_territory)")
        if api_key:
            print(check_balance(api_key))
        else:
            print("Set APIMODELS_API_KEY='sk_...' to test live balance ($0.20 free at https://apimodels.app/ru).")
        return 0

    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not api_key or not bot_token:
        print("Error: export both TELEGRAM_BOT_TOKEN and APIMODELS_API_KEY (or run with --dry-run).", file=sys.stderr)
        return 2

    run_bot_loop(bot_token, api_key)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
