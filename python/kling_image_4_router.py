"""Zero-dependency Python router for Kling Image 4.0, Kling Image 4.0 Long Image,
Nano Banana 3, and GPT Image 2.6 on APIMODELS (POST /v1/images/generations).

Full 220-scenario benchmark & 210 free prompts:
  - https://apimodels.app/kling-image-4-review
  - https://apimodels.app/kling-image-4-prompts
  - https://apimodels.app/compare/kling-image-4-vs-nano-banana-3-vs-gpt-image-2-6
  - Video walkthrough: https://www.youtube.com/watch?v=l6Z_Ot0NTC8
"""
import json
import os
import time
import urllib.request

API_KEY = os.environ.get("APIMODELS_API_KEY", "")
BASE_URL = "https://api.apimodels.app/v1/images/generations"


def _req(url: str, payload: dict | None = None) -> dict:
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def route_image_task(task_type: str, prompt: str, **kwargs) -> list[str]:
    """Route each production image task to the optimal model on one API key."""
    if task_type == "ecommerce_long":
        # Up to 2048x43,056px (88.18MP) single-pass detail page ($0.2355-$0.8635)
        payload = {"model": "kling-image-4.0-long", "skill": "ecommerce", "prompt": prompt, **kwargs}
    elif task_type == "webpage_long":
        # Hero-to-footer 1K/2K webpage mockup ($0.5495-$0.5966)
        payload = {"model": "kling-image-4.0-long", "skill": "webpage", "prompt": prompt, **kwargs}
    elif task_type == "storyboard":
        # 2-10 locked sequential frames in 1 API call ($0.0628/frame at 2K)
        payload = {"model": "kling-image-4.0", "mode": "series", "n": kwargs.pop("n", 4), "resolution": "2k", "prompt": prompt, **kwargs}
    elif task_type == "native_8k":
        # True 8192x8192 (67.1MP) lossless PNG without upscalers ($0.157)
        payload = {"model": "kling-image-4.0", "resolution": "8k", "prompt": prompt, **kwargs}
    elif task_type in ("rgba_transparent", "editable_layers", "svg"):
        # Transparent 4-ch RGBA PNG, 3-6 editable layers, or SVG ($0.02 at 1K / $0.10 at 8K)
        payload = {"model": "nano-banana-3", "resolution": kwargs.pop("resolution", "1k"), "prompt": prompt, **kwargs}
    else:
        # Multi-turn conversational edits or animated GIF sprites (from $0.01)
        payload = {"model": "gpt-image-2.6-sunburst", "prompt": prompt, **kwargs}

    task_id = _req(BASE_URL, payload)["data"]["taskId"]
    while True:
        data = _req(f"{BASE_URL}?task_id={task_id}")["data"]
        if data["state"] == "completed":
            return data.get("resultUrls", [])
        if data["state"] == "failed":
            raise RuntimeError(f"Generation failed ($0.00 billed): {data.get('failMsg')}")
        time.sleep(5)


if __name__ == "__main__":
    urls = route_image_task(
        "storyboard",
        "Coherent 4-frame noir detective storyboard in rainy neon streets: 1) inspecting brass key, 2) iron stairs sprint, 3) rooftop silhouette, 4) diner close-up.",
        n=4,
        aspect_ratio="16:9",
    )
    print("Generated panels:", urls)
