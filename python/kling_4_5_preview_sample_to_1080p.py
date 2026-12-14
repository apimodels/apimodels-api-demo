#!/usr/bin/env python3
"""
Zero-dependency Python 3.9+ runner for Kling 4.5 Preview (kling-4.5-preview) on APIMODELS:
  1) 480p Sample Mode ($0.065/s, 3-45s or "auto", up to 52k ASCII / 22k CJK storyboard prompts)
  2) 14-day draft_task_id promotion to frame-locked 1080p master ($0.25/s)
  3) Optional 4K UHD super-resolution chaining via FlashVSR (flashvsr)

Usage:
  python3 starter/kling_4_5_preview_sample_to_1080p.py dry-run
  APIMODELS_API_KEY="sk-..." python3 starter/kling_4_5_preview_sample_to_1080p.py sample
  APIMODELS_API_KEY="sk-..." python3 starter/kling_4_5_preview_sample_to_1080p.py promote <480p_task_id>
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request

BASE_URL = "https://api.apimodels.app/v1/video/generations"
RATE_480P = 0.065
RATE_1080P = 0.25


def api_json(method: str, url: str, api_key: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "apimodels-kling45-starter/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def submit_and_poll(api_key: str, payload: dict) -> tuple[str, str]:
    created = api_json("POST", BASE_URL, api_key, payload)
    if created.get("code") != 200:
        raise SystemExit(f"Rejected before billing ($0 charged): {created.get('msg')}")
    task_id = created["data"]["taskId"]
    print(f"Submitted taskId={task_id} (model={payload.get('model')}) ...")
    while True:
        q_url = f"{BASE_URL}?{urllib.parse.urlencode({'task_id': task_id})}"
        info = api_json("GET", q_url, api_key)["data"]
        state = info.get("state")
        if state == "completed":
            mp4 = info["resultUrls"][0]
            print(f"Completed: {mp4}")
            return task_id, mp4
        if state == "failed":
            raise SystemExit(f"Task {task_id} failed ($0 charged): {info.get('failMsg')}")
        time.sleep(10)


def print_dry_run() -> None:
    takes, sec = 10, 15
    direct_1080p = takes * sec * RATE_1080P
    sample_pipeline = takes * sec * RATE_480P + 1 * sec * RATE_1080P
    saved_pct = (1.0 - sample_pipeline / direct_1080p) * 100.0
    print("=== Kling 4.5 Preview (kling-4.5-preview) Unit Economics Dry-Run ===")
    print(f"Endpoint       : POST {BASE_URL}")
    print(f"480p Sample    : ${RATE_480P:.3f}/s  (3s=${3*RATE_480P:.3f}, 15s=${15*RATE_480P:.3f}, 45s=${45*RATE_480P:.3f})")
    print(f"1080p Final    : ${RATE_1080P:.2f}/s   (5s=${5*RATE_1080P:.2f}, 15s=${15*RATE_1080P:.2f}, 45s=${45*RATE_1080P:.2f})")
    print(f"10x{sec}s Direct : ${direct_1080p:.2f}")
    print(f"10x{sec}s Sample + 1x{sec}s draft_task_id 1080p: ${sample_pipeline:.2f} (saves {saved_pct:.1f}%)")


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "dry-run"
    if cmd == "dry-run":
        print_dry_run()
        return

    api_key = os.environ.get("APIMODELS_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Set APIMODELS_API_KEY first (get a key at https://apimodels.app)")

    if cmd == "sample":
        submit_and_poll(
            api_key,
            {
                "model": "kling-4.5-preview",
                "resolution": "480p",
                "duration": 10,
                "aspect_ratio": "16:9",
                "prompt": (
                    "[00:00-00:04] Macro 360-degree studio orbit around a faceted amber crystal perfume bottle "
                    "with embossed gold lettering on rippling dark slate water. "
                    "[00:04-00:07] Smooth pull-back as hands lift the magnetic velvet box lid with a crisp snap. "
                    "[00:07-00:10] Close-up as the presenter smiles and says: \"One unbroken shot, crisp reflections.\""
                ),
            },
        )
    elif cmd == "promote" and len(sys.argv) > 2:
        submit_and_poll(api_key, {"model": "kling-4.5-preview", "draft_task_id": sys.argv[2]})
    else:
        raise SystemExit("Commands: dry-run | sample | promote <480p_task_id>")


if __name__ == "__main__":
    main()
