#!/usr/bin/env python3
"""
Zero-Dependency Two-Stage Clean-RGBA -> 7-Model Cloud 3D Mesh Router
(ByteDance Seed3D 3.0, Tencent Hunyuan 3D 3.6 & Flash, Tripo H3.5 / H3.1 / P1 / P2)

Benchmark & Pricing: https://apimodels.app/access/ai-3d-model-generator-api
Interactive 3D Space: https://huggingface.co/spaces/apimodels/AI-3D-Mesh-Generator-Seed3D-Hunyuan-Tripo
Zero-VRAM ComfyUI Pack: https://github.com/apimodels/ComfyUI-APIMODELS
"""
import argparse
import json
import os
import time
import urllib.parse
import urllib.request

BASE_URL = "https://api.apimodels.app/v1"
API_KEY = os.environ.get("APIMODELS_API_KEY", "")


def api_json(method: str, path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        f"{BASE_URL}/{path}",
        data=data,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "apimodels-api-demo/3d-router",
        },
        method=method,
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def poll_task(kind: str, task_id: str, interval: int = 5, timeout: int = 600) -> dict:
    deadline = time.time() + timeout
    q = urllib.parse.urlencode({"task_id": task_id})
    while time.time() < deadline:
        data = api_json("GET", f"{kind}/generations?{q}")["data"]
        if data["state"] == "completed":
            return data
        if data["state"] == "failed":
            raise RuntimeError(f"{kind} task {task_id} failed ($0.00 charged): {data.get('failMsg')}")
        time.sleep(interval)
    raise TimeoutError(f"Task {task_id} exceeded {timeout}s wait window")


def make_rgba_cutout(prompt: str) -> str:
    """Step 1 ($0.02): True 4-channel RGBA PNG via Nano Banana 3 so floor shadows never extrude into 3D."""
    sub = api_json("POST", "images/generations", {
        "model": "nano-banana-3",
        "prompt": f"{prompt}, clean 3/4 isometric product view, neutral lighting, zero cast shadow, isolated object",
        "resolution": "1K",
        "aspect_ratio": "1:1",
        "background": "transparent",
        "output_format": "png",
        "async": True,
    })
    return poll_task("images", sub["data"]["taskId"], interval=3)["resultUrls"][0]


def build_3d_request(workload: str, image_url: str | None, prompt: str | None, trial_smoke: bool = False) -> dict:
    if trial_smoke:
        return {"model": "seed3d-3.0", "image_url": image_url, "geometry_quality": "low", "texture": False, "format": "glb"}
    if workload == "webgl_lowpoly":
        body = {"model": "tripo-p1", "texture": True}
        body["image_url" if image_url else "prompt"] = image_url or prompt
        return body
    if workload == "blender_quad":
        body = {"model": "tripo-p2", "texture": True, "quad": True}
        body["image_url" if image_url else "prompt"] = image_url or prompt
        return body
    if workload == "apple_ar_usdz":
        return {"model": "seed3d-3.0", "image_url": image_url, "geometry_quality": "medium", "texture": True, "texture_quality": "4k", "format": "usdz"}
    if workload == "slicer_stl":
        return {"model": "seed3d-3.0", "image_url": image_url, "geometry_quality": "high", "texture": False, "format": "stl"}
    return {"model": "seed3d-3.0", "image_url": image_url, "geometry_quality": "medium", "texture": True, "texture_quality": "4k", "format": "glb"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workload", default="pbr_glb", choices=["pbr_glb", "webgl_lowpoly", "blender_quad", "apple_ar_usdz", "slicer_stl"])
    ap.add_argument("--image-url", default="https://r2.apimodels.app/assets/muse-cases/20261030-cafe-date/ref-head.jpg")
    ap.add_argument("--prompt", default=None)
    ap.add_argument("--prep-rgba", action="store_true")
    ap.add_argument("--trial-smoke", action="store_true", help="Run $0.168 untextured GLB smoke test inside $0.20 trial")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.dry_run:
        print(json.dumps(build_3d_request(args.workload, args.image_url, args.prompt, trial_smoke=args.trial_smoke), indent=2))
        raise SystemExit(0)
    if not API_KEY:
        raise SystemExit("Set APIMODELS_API_KEY first (get $0.20 free credit at https://apimodels.app/console/api-keys).")
    src_img = make_rgba_cutout(args.prompt) if (args.prep_rgba and args.prompt) else args.image_url
    req = build_3d_request(args.workload, src_img, args.prompt, trial_smoke=args.trial_smoke)
    sub = api_json("POST", "3d/generations", req)
    out = poll_task("3d", sub["data"]["taskId"])
    print("Delivered 3D files:", out.get("resultUrls", []))
