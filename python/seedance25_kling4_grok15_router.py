"""Scenario-based AI Video Router for APIMODELS (https://apimodels.app).

Zero-dependency Python 3 script dispatching video generation jobs across the three
2026 flagship native-audio families behind one unified async endpoint
(`POST https://api.apimodels.app/v1/video/generations`):

1. Grok Imagine Video 1.5 / 1.5 Lite ($0.01/s to $0.08/s, 1-15s, up to 7 ref images)
2. Kling 4.0 / 4.0 Flash ($0.094/s to $0.235/s, 3-30s, first/middle/last keyframes & @subject)
3. Doubao Seedance 2.5 / Lite ($2.50 flat 15s/30s 720p Lite, or 4-30s up to 50 ref assets & 1080p)

Full benchmark & cost breakdown:
  https://apimodels.app/blog/grok-imagine-vs-seedance-vs-kling
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request

BASE_URL = "https://api.apimodels.app/v1"
API_KEY = os.environ.get("APIMODELS_API_KEY", "")


def build_video_payload(job: dict) -> dict:
    """Select the optimal flagship video tier based on duration, resolution, and control inputs."""
    duration = int(job.get("duration", 4))
    resolution = job.get("resolution", "720p")
    ref_images = job.get("images", [])

    # Route 1: Start / middle / end keyframe choreography -> Kling 4.0 or Kling 4.0 Flash
    if job.get("keyframe_urls") or job.get("last_frame_url"):
        model = "kling-4.0-flash" if (resolution == "720p" and duration <= 20) else "kling-4.0"
        payload = {
            "model": model,
            "prompt": job["prompt"],
            "first_frame_url": job["first_frame_url"],
            "duration": duration,
            "resolution": resolution,
        }
        if job.get("keyframe_urls"):
            payload["keyframe_urls"] = job["keyframe_urls"]
        if job.get("last_frame_url"):
            payload["last_frame_url"] = job["last_frame_url"]
        return payload

    # Route 2: 15s or 30s 720p narrative clips (<=9 JPG/PNG refs) -> Seedance 2.5 Lite ($2.50 flat)
    if duration in (15, 30) and resolution == "720p" and len(ref_images) <= 9 and not job.get("ref_videos"):
        payload = {
            "model": "seedance-2.5-lite",
            "prompt": job["prompt"],
            "duration": duration,
            "aspect_ratio": job.get("aspect_ratio", "16:9"),
        }
        if ref_images:
            payload["reference_image_urls"] = ref_images
        return payload

    # Route 3: >15s custom length or heavy multimodal context (up to 50 refs) -> Seedance 2.5
    if duration > 15 or job.get("ref_videos") or len(ref_images) > 7:
        return {
            "model": "seedance-2.5",
            "prompt": job["prompt"],
            "duration": duration,
            "resolution": resolution,
            "aspect_ratio": job.get("aspect_ratio", "16:9"),
        }

    # Route 4: Fast 1-15s clips w/ native synced audio -> Grok Video 1.5 Lite ($0.01/s+) or 1.5
    model = "grok-imagine-video-1.5-lite" if (job.get("draft") and len(ref_images) <= 1) else "grok-imagine-video-1.5"
    payload = {
        "model": model,
        "prompt": job["prompt"],
        "duration": duration,
        "resolution": resolution,
        "aspect_ratio": job.get("aspect_ratio", "16:9"),
    }
    if ref_images:
        payload["images"] = ref_images
    return payload


def _http_json(method: str, url: str, headers: dict, body: dict | None = None) -> tuple[dict, dict]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as resp:
        resp_headers = {k.lower(): v for k, v in resp.headers.items()}
        return json.loads(resp.read().decode("utf-8")), resp_headers


def run_video_job(job: dict) -> dict:
    if not API_KEY:
        raise SystemExit("Set APIMODELS_API_KEY before running this script.")

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    payload = build_video_payload(job)
    print(f"Submitting to {payload['model']} ({payload.get('resolution', '720p')}, {payload['duration']}s)...")

    created, resp_headers = _http_json("POST", f"{BASE_URL}/video/generations", headers, payload)
    req_id = resp_headers.get("x-apimodels-request-id")
    task_id = created["data"]["taskId"]

    while True:
        qs = urllib.parse.urlencode({"task_id": task_id})
        polled, _ = _http_json("GET", f"{BASE_URL}/video/generations?{qs}", headers)
        poll_data = polled["data"]
        state = poll_data["state"]
        if state == "completed":
            settled_cost = None
            if req_id:
                rec, _ = _http_json("GET", f"{BASE_URL}/records/{req_id}", headers)
                settled_cost = rec.get("data", {}).get("cost")
            return {
                "model": payload["model"],
                "task_id": task_id,
                "cost_usd": settled_cost,
                "result_urls": poll_data.get("resultUrls", []),
            }
        if state == "failed":
            raise RuntimeError(f"Task {task_id} failed ($0.00 billed): {poll_data}")
        time.sleep(5)


if __name__ == "__main__":
    # Default sample: 4-second 480p Grok Video 1.5 Lite draft ($0.04 total, fits inside signup trial credit)
    sample_job = {
        "prompt": "Raindrops rippling across a neon-lit Tokyo puddle at night, distant tram bell and soft rain audio",
        "duration": 4,
        "resolution": "480p",
        "draft": True,
    }
    if "--dry-run" in sys.argv:
        for label, j in [
            ("draft_4s", sample_job),
            ("kling_keyframes", {"prompt": "Mug reveal", "first_frame_url": "https://example.com/a.jpg", "last_frame_url": "https://example.com/b.jpg", "duration": 5, "resolution": "1080p"}),
            ("seedance_lite_30s", {"prompt": "30s rooftop monologue", "duration": 30, "resolution": "720p", "images": ["https://example.com/ref1.jpg"]}),
            ("seedance_full_20s", {"prompt": "20s multi-angle chase", "duration": 20, "resolution": "1080p"}),
        ]:
            print(f"[{label}] -> {build_video_payload(j)['model']}")
    else:
        print(run_video_job(sample_job))
