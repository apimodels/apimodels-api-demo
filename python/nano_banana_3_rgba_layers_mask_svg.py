#!/usr/bin/env python3
"""
Nano Banana 3 (`nano-banana-3` / `gemini-nano-banana-3`) — Zero-Dependency Python 3 Reference
=============================================================================================
Endpoint : POST https://api.apimodels.app/v1/images/generations
Docs     : https://apimodels.app/docs/nano-banana-3
Pricing  : https://apimodels.app/access/nano-banana-3-api-pricing
Review   : https://apimodels.app/blog/nano-banana-3-deep-review

Verified Flat Per-Output Pricing on APIMODELS (Dec 2026):
  - 0.5K (512px) / 1K : $0.02 / image ($0.019 w/ 5% invite — 40.5% below Google Official $0.0336 base)
  - 2K                : $0.03 / image ($0.0285 w/ 5% invite — 40.5% below Google Official $0.0504 base)
  - 4K                : $0.06 / image ($0.057 w/ 5% invite — 47.1% below Google Official $0.1134 base)
  - 8K (up to 10880px): $0.10 / image ($0.095 w/ 5% invite — 70.6% below Google Official $0.3402+ base, 16.7% below KIE $0.12)
  - 1K 3-Layer Split  : $0.06 / 3 layers (3 x $0.02 — 33.3% below KIE $0.09)
  - Layered SVG (`output_format: "svg"`) & Binary Mask (`mask_url`): Supported on the same endpoint
  - Failed tasks      : $0.00 (automatically refunded)

Usage:
  export APIMODELS_API_KEY="sk_..."
  python3 python/nano_banana_3_rgba_layers_mask_svg.py --mode rgba
  python3 python/nano_banana_3_rgba_layers_mask_svg.py --mode layers
  python3 python/nano_banana_3_rgba_layers_mask_svg.py --mode svg
  python3 python/nano_banana_3_rgba_layers_mask_svg.py --mode mask --image https://... --mask https://...
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

API_URL = "https://api.apimodels.app/v1/images/generations"


def request_json(method: str, url: str, api_key: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "apimodels-api-demo/nb3-python",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc


def run_and_poll(api_key: str, payload: dict[str, Any], poll_interval: float = 3.0, timeout_sec: float = 300.0) -> dict[str, Any]:
    created = request_json("POST", API_URL, api_key, payload)
    task_id = created.get("data", {}).get("taskId")
    if not task_id:
        raise RuntimeError(f"Unexpected create response: {created}")
    print(f"Created task: {task_id}")

    deadline = time.time() + timeout_sec
    poll_url = f"{API_URL}?{urllib.parse.urlencode({'task_id': task_id})}"
    while time.time() < deadline:
        time.sleep(poll_interval)
        status = request_json("GET", poll_url, api_key)
        data = status.get("data", {})
        state = data.get("state")
        if state == "completed":
            return data
        if state == "failed":
            raise RuntimeError(f"Task failed ({data.get('failCode')}): {data.get('failMsg')}")
        print(f"  state={state} ...")
    raise TimeoutError(f"Timed out after {timeout_sec}s waiting for task {task_id}")


def build_example_payload(mode: str, image_url: str | None, mask_url: str | None) -> dict[str, Any]:
    if mode == "rgba":
        return {
            "model": "nano-banana-3",
            "prompt": "Die-cut vinyl sticker of a retro shiba inu astronaut holding a bowl of ramen, crisp white border, isolated on transparent background",
            "aspect_ratio": "1:1",
            "resolution": "1K",
            "output_format": "png",
            "background": "transparent",
            "thinking_level": "medium",
        }
    if mode == "layers":
        return {
            "model": "nano-banana-3",
            "prompt": "Minimalist mechanical keyboard launch hero banner on an oak studio desk",
            "aspect_ratio": "16:9",
            "resolution": "1K",
            "layers": [
                "clean sunlit oak studio desk background without products or text",
                "anodized 75-percent aluminum wireless mechanical keyboard",
                "floating bold typographic badge reading STUDIO 75 PRO",
            ],
        }
    if mode == "svg":
        return {
            "model": "nano-banana-3",
            "prompt": "Clean geometric SaaS brand emblem of an interconnected prism network, flat vector design",
            "aspect_ratio": "1:1",
            "resolution": "1K",
            "output_format": "svg",
        }
    if mode == "mask":
        if not image_url or not mask_url:
            raise ValueError("--mode mask requires both --image <url_or_data_uri> and --mask <url_or_data_uri>")
        return {
            "model": "nano-banana-3",
            "prompt": "Replace the masked region with a glowing vintage brass lantern, preserving surrounding lighting and textures",
            "resolution": "1K",
            "image_urls": [image_url],
            "mask_url": mask_url,
        }
    raise ValueError(f"Unknown mode: {mode}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Nano Banana 3 API reference runner on APIMODELS")
    parser.add_argument("--mode", choices=["rgba", "layers", "svg", "mask"], default="rgba")
    parser.add_argument("--image", help="Base image URL or data URI (required for --mode mask)")
    parser.add_argument("--mask", help="Binary PNG mask URL or data URI (white=editable, black=locked)")
    parser.add_argument("--dry-run", action="store_true", help="Print request JSON without calling the API")
    args = parser.parse_args()

    payload = build_example_payload(args.mode, args.image, args.mask)
    if args.dry_run:
        print(json.dumps(payload, indent=2))
        return 0

    api_key = os.environ.get("APIMODELS_API_KEY", "").strip()
    if not api_key:
        print("Error: set APIMODELS_API_KEY first (https://apimodels.app/console/api-keys)", file=sys.stderr)
        return 1

    result = run_and_poll(api_key, payload)
    print(json.dumps({"resultUrls": result.get("resultUrls", [])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
