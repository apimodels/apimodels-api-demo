#!/usr/bin/env python3
"""
Seedance 2.0 Mini ($0.0225-$0.028/s) & Seedance 2.0 Fast ($0.050/s) 100-Clip Batch Video Runner
Zero third-party dependencies (Python 3.9+ stdlib only).

Features:
- Auto-routes real-person / persistent asset:// shots to BytePlus Official Direct
  (`seedance-2.0-mini` $0.028/s or `seedance-2.0-fast` $0.050/s, calling `/v1/official/video/generations`
  automatically whenever an `asset://` portrait URI is present).
- Routes stylized / 2D anime / 3D / e-commerce product shots to `dreamina-seedance-2-0-mini`
  ($0.0225/s at 480p, $0.048/s at 720p — 69% below fal.ai).
- Guards against the `reference_video_urls` (source_seconds + output_seconds) billing multiplier.
- `--smoke-test` runs a single 5s 480p multimodal clip ($0.1125) that fits inside the $0.20 signup credit.
- `--dry-run` computes the exact pre-flight USD batch invoice vs BytePlus Official & fal.ai without spending credits.

Usage:
  export APIMODELS_API_KEY="sk-your-key"
  python3 python/seedance_2_0_mini_fast_batch_100.py --dry-run
  python3 python/seedance_2_0_mini_fast_batch_100.py --smoke-test
  python3 python/seedance_2_0_mini_fast_batch_100.py --manifest shots.jsonl --concurrency 5
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

BASE_URL = os.environ.get("APIMODELS_BASE_URL", "https://api.apimodels.app/v1").rstrip("/")

# Verified live per-second USD rates (no reference video input), checked 2026-12-27
RATES_PER_SEC: dict[str, dict[str, float]] = {
    "dreamina-seedance-2-0-mini": {"480p": 0.0225, "720p": 0.0480},
    "seedance-2.0-mini": {"480p": 0.0280, "720p": 0.0590},
    "seedance-2.0-fast": {"480p": 0.0500, "720p": 0.1060},
    "dreamina-seedance-2-0-fast": {"480p": 0.0644, "720p": 0.1372},
}

FAL_RATES_PER_SEC: dict[str, dict[str, float]] = {
    "mini": {"480p": 0.0721, "720p": 0.1550},
    "fast": {"480p": 0.1125, "720p": 0.2420},
}

DEFAULT_DEMO_SHOTS: list[dict[str, Any]] = [
    {
        "id": "shot-01-anime-convenience-store",
        "prompt": (
            "Vertical 9:16 2D anime short drama cut: rain-streaked convenience store window at midnight, "
            "protagonist turns toward camera under warm fluorescent light, crisp raindrop foley and distant traffic."
        ),
        "duration": 5,
        "resolution": "480p",
        "aspect_ratio": "9:16",
        "tier": "mini",
        "real_person": False,
    },
    {
        "id": "shot-02-ecommerce-sku-card",
        "prompt": (
            "Vertical 9:16 studio product macro: frosted amber serum bottle rotating slowly on wet black basalt, "
            "soft water ripple reflections and subtle glass chime sound."
        ),
        "duration": 5,
        "resolution": "480p",
        "aspect_ratio": "9:16",
        "tier": "mini",
        "real_person": False,
    },
    {
        "id": "shot-03-social-720p-reel",
        "prompt": (
            "Dynamic 9:16 handheld tracking shot following a street-food chef tossing a flaming wok in an open night "
            "market, crackling oil sizzle and lively crowd ambience."
        ),
        "duration": 5,
        "resolution": "720p",
        "aspect_ratio": "9:16",
        "tier": "fast",
        "real_person": True,
    },
]


def choose_route(shot: dict[str, Any]) -> tuple[str, str]:
    """Return (model_id, endpoint_path) based on tier, real-person flag, and asset:// URIs."""
    refs = shot.get("reference_image_urls") or []
    vid_refs = shot.get("reference_video_urls") or []
    uses_asset_uri = any(str(u).startswith("asset://") for u in [*refs, *vid_refs])
    real_person = bool(shot.get("real_person")) or uses_asset_uri
    tier = shot.get("tier", "mini")

    if tier == "fast":
        model = "seedance-2.0-fast"
    else:
        model = "seedance-2.0-mini" if real_person else "dreamina-seedance-2-0-mini"

    endpoint = "/official/video/generations" if uses_asset_uri else "/video/generations"
    return model, endpoint


def estimate_cost(shot: dict[str, Any], model: str) -> tuple[float, float, str | None]:
    res = shot.get("resolution", "480p")
    dur = int(shot.get("duration", 5))
    rate = RATES_PER_SEC[model][res]
    fal_family = "fast" if "fast" in model else "mini"
    fal_rate = FAL_RATES_PER_SEC[fal_family][res]

    warning = None
    if shot.get("reference_video_urls"):
        warning = (
            "reference_video_urls attached: upstream bills (source_video_seconds + output_seconds). "
            "Prefer reference_image_urls (@image1..@image9) + first_frame_url unless motion transfer is required."
        )
    return round(rate * dur, 4), round(fal_rate * dur, 4), warning


def api_request(method: str, path: str, api_key: str, payload: dict[str, Any] | None = None) -> tuple[dict[str, Any], str | None]:
    url = f"{BASE_URL}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "apimodels-seedance-mini-fast-batch/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        req_id = resp.headers.get("x-apimodels-request-id")
        return json.loads(resp.read().decode("utf-8")), req_id


def run_single_shot(shot: dict[str, Any], api_key: str, poll_interval: int = 6) -> dict[str, Any]:
    model, endpoint = choose_route(shot)
    body: dict[str, Any] = {
        "model": model,
        "prompt": shot["prompt"],
        "resolution": shot.get("resolution", "480p"),
        "duration": int(shot.get("duration", 5)),
        "aspect_ratio": shot.get("aspect_ratio", "9:16"),
        "generate_audio": bool(shot.get("generate_audio", True)),
    }
    for opt in ("first_frame_url", "last_frame_url", "reference_image_urls", "reference_video_urls", "reference_audio_urls"):
        if shot.get(opt):
            body[opt] = shot[opt]

    t0 = time.time()
    created, req_id = api_request("POST", endpoint, api_key, body)
    task_id = created["data"]["taskId"]

    while True:
        time.sleep(poll_interval)
        query = f"{endpoint}?{urllib.parse.urlencode({'task_id': task_id})}"
        polled, _ = api_request("GET", query, api_key)
        state = polled["data"]["state"]
        if state in ("completed", "failed"):
            elapsed = round(time.time() - t0, 1)
            return {
                "id": shot.get("id", task_id),
                "model": model,
                "task_id": task_id,
                "request_id": req_id,
                "state": state,
                "elapsed_s": elapsed,
                "urls": polled["data"].get("resultUrls", []),
                "fail_msg": polled["data"].get("failMsg"),
            }


def load_shots(manifest: str | None, scale_to_100: bool) -> list[dict[str, Any]]:
    if manifest:
        with open(manifest, "r", encoding="utf-8") as fh:
            shots = [json.loads(line) for line in fh if line.strip()]
    else:
        shots = list(DEFAULT_DEMO_SHOTS)
    if scale_to_100:
        shots = [{**shots[i % len(shots)], "id": f"batch-{i + 1:03d}"} for i in range(100)]
    return shots


def main() -> None:
    parser = argparse.ArgumentParser(description="Seedance 2.0 Mini & Fast 100-Clip Batch Video Runner")
    parser.add_argument("--manifest", help="Path to JSONL shot manifest")
    parser.add_argument("--concurrency", type=int, default=5, help="Parallel worker count (default: 5)")
    parser.add_argument("--dry-run", action="store_true", help="Print 100-clip invoice comparison without calling API")
    parser.add_argument("--smoke-test", action="store_true", help="Run 1x 5s 480p clip ($0.1125, fits $0.20 free trial)")
    args = parser.parse_args()

    shots = [DEFAULT_DEMO_SHOTS[0]] if args.smoke_test else load_shots(args.manifest, scale_to_100=args.dry_run and not args.manifest)

    total_ours = 0.0
    total_fal = 0.0
    print(f"{'Shot ID':<34} {'Routed Model':<28} {'Spec':<10} {'APIMODELS':>10} {'fal.ai':>10}")
    print("-" * 96)
    for idx, s in enumerate(shots):
        model, _ = choose_route(s)
        ours, fal, warn = estimate_cost(s, model)
        total_ours += ours
        total_fal += fal
        if idx < 8 or not args.dry_run:
            spec = f"{s.get('duration', 5)}s {s.get('resolution', '480p')}"
            print(f"{s.get('id', f'shot-{idx+1}'):<34} {model:<28} {spec:<10} ${ours:>9.4f} ${fal:>9.4f}")
            if warn:
                print(f"  [!] {warn}")
    if args.dry_run and len(shots) > 8:
        print(f"  ... ({len(shots) - 8} additional shots omitted from preview)")
    print("-" * 96)
    pct = round((1 - total_ours / total_fal) * 100, 1) if total_fal else 0.0
    print(f"Batch Total ({len(shots)} clips): APIMODELS ${total_ours:.2f} vs fal.ai ${total_fal:.2f} (-{pct}% saved)")

    if args.dry_run:
        return

    api_key = os.environ.get("APIMODELS_API_KEY", "").strip()
    if not api_key:
        sys.exit("Error: set APIMODELS_API_KEY environment variable first (or pass --dry-run).")

    results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as pool:
        futs = [pool.submit(run_single_shot, s, api_key) for s in shots]
        for f in concurrent.futures.as_completed(futs):
            res = f.result()
            results.append(res)
            print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
