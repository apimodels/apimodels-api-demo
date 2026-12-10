#!/usr/bin/env python3
"""Zero-dependency Python 3.9+ quickstart for the Kling 25-Model Suite on APIMODELS.

Covers four flagship workflows behind one unified endpoint (`POST https://api.apimodels.app/v1/video/generations`):
  1. kling_4_0_flash — Fast 9:16 keyframe-controlled video w/ native audio ($0.094/s; kling-4.0 720p $0.157/s, 1080p $0.235/s)
  2. motion_control  — Full-body + facial motion transfer from driving video ($0.06-$0.15/s)
  3. lip_sync        — Phoneme-accurate video lip-sync ($0.067 / 5s, $0 face-detection call)
  4. avatar_5min     — Up to 300s (5-minute) talking presenter avatar from 1 portrait + audio ($0.054/s Std, $0.11/s Pro 1080p)

Pricing hub & zero-code Playgrounds:
  https://apimodels.app/access/kling-api-pricing
  https://apimodels.app/models/kling-4.0
  https://apimodels.app/models/kling-motion-control
  https://apimodels.app/models/kling-lip-sync
  https://apimodels.app/models/kling-avatar
"""

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = os.environ.get("APIMODELS_BASE_URL", "https://api.apimodels.app/v1").rstrip("/")
API_KEY = os.environ.get("APIMODELS_API_KEY", "")


def http_json(method: str, url: str, payload: dict | None = None) -> tuple[dict, dict]:
    if not API_KEY:
        raise SystemExit("Set APIMODELS_API_KEY first (get $0.20 trial credit at https://apimodels.app)")
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "apimodels-kling-suite-quickstart/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            headers = {k.lower(): v for k, v in resp.headers.items()}
            return json.loads(resp.read().decode("utf-8")), headers
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {err.code} on {url}: {body}") from err


def submit_and_poll(payload: dict, poll_interval: float = 5.0, max_wait: float = 600.0) -> dict:
    created, resp_headers = http_json("POST", f"{BASE_URL}/video/generations", payload)
    req_id = resp_headers.get("x-apimodels-request-id")
    task_id = created["data"]["taskId"]
    print(f"[submitted] model={payload['model']} task_id={task_id} request_id={req_id}")

    deadline = time.time() + max_wait
    while time.time() < deadline:
        qs = urllib.parse.urlencode({"task_id": task_id})
        polled, _ = http_json("GET", f"{BASE_URL}/video/generations?{qs}")
        poll_data = polled["data"]
        state = poll_data.get("state")
        if state == "completed":
            urls = poll_data.get("resultUrls") or []
            settled_cost = None
            if req_id:
                rec, _ = http_json("GET", f"{BASE_URL}/records/{req_id}")
                settled_cost = rec.get("data", {}).get("cost")
            result = {
                "model": payload["model"],
                "task_id": task_id,
                "result_urls": urls,
                "cost_usd": settled_cost,
            }
            print(json.dumps(result, indent=2))
            return result
        if state in ("failed", "error", "canceled"):
            raise RuntimeError(f"Task {task_id} failed ($0.00 charged): {json.dumps(poll_data)}")
        time.sleep(poll_interval)
    raise TimeoutError(f"Task {task_id} still running after {max_wait}s; resume with GET /video/generations?task_id={task_id}")


EXAMPLES = {
    "kling_4_0_flash": {
        "model": "kling-4.0-flash",
        "prompt": "Vertical 9:16 handheld neon street food closeup in Tokyo rain, shallow depth of field, natural steam and sizzling ambient audio",
        "duration": 5,
        "aspect_ratio": "9:16",
        "resolution": "720p",
    },
    "motion_control": {
        "model": "kling-3.0-motion-control",
        "prompt": "Keep character outfit and studio lighting consistent while transferring dance choreography",
        "image_url": "https://apimodels.app/samples/character-front.png",
        "video_url": "https://apimodels.app/samples/dance-driver-5s.mp4",
        "character_orientation": "video",
    },
    "lip_sync": {
        "model": "kling-lip-sync",
        "video_url": "https://apimodels.app/samples/presenter-720p.mp4",
        "audio_url": "https://apimodels.app/samples/en-voiceover-5s.mp3",
    },
    "avatar_5min": {
        "model": "kling-avatar",
        "prompt": "Calm founder speaking naturally to camera with subtle head nods",
        "image_url": "https://apimodels.app/samples/founder-portrait.png",
        "audio_url": "https://apimodels.app/samples/product-walkthrough-30s.mp3",
        "mode": "std",
    },
}


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "dry-run"
    if mode == "dry-run":
        print("Available Kling 25-Model payloads (pass key name to run live):")
        print(json.dumps(EXAMPLES, indent=2))
        sys.exit(0)
    if mode not in EXAMPLES:
        raise SystemExit(f"Unknown mode '{mode}'. Choose from: {', '.join(EXAMPLES)}")
    submit_and_poll(EXAMPLES[mode])
