# APIMODELS — Official API Examples

[![APIMODELS 30d Reliability](https://apimodels.app/api/v1/badge/overall.svg)](https://apimodels.app/reliability) [![Kling 4.5 Rate & Status](https://apimodels.app/api/v1/badge/kling-4.5.svg)](https://apimodels.app/models/kling-4.5) [![Seedance 2.0 Mini](https://apimodels.app/api/v1/badge/seedance-2.0-mini.svg)](https://apimodels.app/access/seedance-2-0-mini-fast-api) [![Nano Banana 3](https://apimodels.app/api/v1/badge/nano-banana-3.svg)](https://apimodels.app/models/nano-banana-3) [![GPT-6 Luna](https://apimodels.app/api/v1/badge/gpt-6-luna.svg)](https://apimodels.app/models/gpt-6-luna)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Website](https://img.shields.io/badge/Website-apimodels.app-F5FF60)](https://apimodels.app)
[![Docs](https://img.shields.io/badge/Docs-API%20Reference-blue)](https://apimodels.app/docs)

Runnable example code for the **[APIMODELS](https://apimodels.app)** unified API —
one API key and one OpenAI‑compatible endpoint to call **image, video, LLM, audio
and embedding** models (GPT‑Image, Gemini, Grok, Seedance, Kling, VEO,
Claude, ElevenLabs and more), at up to **60–95% lower cost** than calling each
provider directly.

> 中文说明见 **[README.zh-CN.md](./README.zh-CN.md)** · На русском (РФ/СНГ, Claude Code & USDT): **[README.ru.md](./README.ru.md)**

These examples use **only the public API**. There are no secrets in this repo — you
bring your own API key, which you generate yourself on our website.

---

## 1. Get your API key

1. Sign in at **[apimodels.app](https://apimodels.app)** with Google or Alipay. Signing up with Google on a
   personal mailbox (such as Gmail or Outlook) or with Alipay gets **$0.10 of trial credit**, once per person.
2. Open **Console → API Keys** and create a key.
3. Export it as an environment variable (every example reads this):

```bash
export APIMODELS_API_KEY="sk-your-key-here"
```

Never hard‑code your key or commit it to git. Copy `.env.example` to `.env` for local use.

## 2. Base URL & auth

| | |
|---|---|
| **Base URL** | `https://api.apimodels.app/v1` |
| **Auth header** | `Authorization: Bearer $APIMODELS_API_KEY` |
| **LLM/chat** | OpenAI‑compatible — point any OpenAI SDK at the base URL above |

## 3. Quick start (cURL)

```bash
# Image — synchronous because `size` is WxH and there is no callback_url.
# Returns the OpenAI shape: { "created": ..., "data": [ { "url": "https://..." } ] }
curl -X POST https://api.apimodels.app/v1/images/generations \
  -H "Authorization: Bearer $APIMODELS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{ "model": "gpt-image-2-lite", "prompt": "a red panda barista, studio light", "size": "1024x1024", "response_format": "url" }'
```

## 4. What your $0.20 trial balance actually buys

New personal Google/Alipay/email signups receive **$0.20** in trial credit (1 account per IP per 48h). Every example in this repo except voice cloning fits inside that on its own:

| Example | Model | Cost per run | Fits in $0.20? |
|---|---|---|---|
| `chat-*` | `claude-sonnet-4-6` | < $0.001 (token‑based) | yes |
| `embeddings.py` | `text-embedding-3-small` | fractions of a cent | yes |
| `text-to-speech.*` | `eleven-tts-flash` | ~$0.004 (min charge) | yes |
| `transcribe.*` | `nemotron-3.5-transcribe` | $0.0025 per audio minute | yes (needs your own audio URL) |
| `image-generation.*` | `nano-banana-3` @ 1K | $0.02 | yes |
| `seedance_2_0_mini_fast_batch_100.py --smoke-test` | `dreamina-seedance-2-0-mini` (5s 480p w/ audio) | **$0.1125** (`seedance-2.0-mini` real-person = **$0.14**) | **yes — full multimodal video + audio** |
| `video-generation.*` | `veo-3.1-lite` | $0.08 flat | yes |
| `voice-clone.sh` | MiniMax voice cloning | **$15.80 once per voice** | **no** — top up first |

Two things worth knowing before you spend:

- **Pick sub-$0.05/s tiers for your $0.20 trial smoke test.** `dreamina-seedance-2-0-mini` is **$0.0225/s** at 480p (5s = **$0.1125**, 69% below fal.ai) and BytePlus Official Direct `seedance-2.0-mini` is **$0.028/s** at 480p (5s = **$0.14**, 20% below official, accepts real-person photos & `asset://`). `seedance-2.0-fast` is **$0.050/s** at 480p (10% below official, 5s = $0.25). Flagship 1080p/4K video models (`seedance-2.6`, `kling-4.5` default 1080p) exceed $0.20 and return `402 Insufficient credits` unless you top up ($10 min, non-expiring). See **[Seedance 2.0 Mini & Fast Batch API Guide](https://apimodels.app/access/seedance-2-0-mini-fast-api)**.
- **Voice cloning is a flat $15.80**, charged once when the clone succeeds. That is
  the upstream custom‑voice fee at cost, not a per‑second rate. Read the warning at
  the top of `curl/voice-clone.sh` before running it.

Failed generations are not charged. Live prices: **[apimodels.app/pricing](https://apimodels.app/pricing)**.

## 5. What's in this repo

| Folder | Language | Examples |
|---|---|---|
| [`curl/`](./curl) | Shell / cURL | image, image edit, video (+poll), chat, text‑to‑speech, speech‑to‑text, voice clone, balance |
| [`python/`](./python) | Python 3 | image, Nano Banana 3 (RGBA PNG, 3–6 layer split, `mask_url`, SVG), **Zero-Dep Multimodal Telegram Bot (`telegram_multimodal_bot_stdlib.py`)**, **Region-403 Doctor & Claude/GPT-6/Gemini Router (`region_403_doctor_and_router.py`)**, **Cloud 3D RGBA-to-GLB/USDZ/STL Router (`clean_rgba_to_3d_router.py`)**, **Seedance 2.0 Mini (`$0.0225–$0.028/s`) & Fast (`$0.050/s`) 100-clip batch runner (`seedance_2_0_mini_fast_batch_100.py`)**, video, Seedance 2.5 / Kling 4.0 / Grok 1.5 tier router, chat (OpenAI SDK), embeddings, TTS, speech‑to‑text, balance |
| [`n8n/`](./n8n) | n8n JSON | Import-ready 403-free Telegram Multimodal Bot workflow (`Claude Sonnet 5.5` + `Google VEO 3.1 Lite` 8s audio MP4 async polling loop) |
| [`node/`](./node) | Node.js (ESM) | image, video, chat (OpenAI SDK), TTS, speech‑to‑text, balance |

## 6. Endpoints covered

| Capability | Method & path | Notes |
|---|---|---|
| Image generation / edit | `POST /images/generations` | Async by default (`data.taskId` → poll `GET /images/generations?task_id=`). Pass a `WxH` `size` and no `callback_url` to get a **synchronous** OpenAI‑shaped reply instead. Pass `image_url` / `image_urls` to edit. |
| Video generation | `POST /video/generations` → `GET /video/generations?task_id=` | Async; poll for the result |
| Chat / LLM | `POST /chat/completions` | OpenAI‑compatible |
| Embeddings | `POST /embeddings` | OpenAI‑compatible |
| Text‑to‑speech | `POST /tts/stream` | Streams audio bytes. This is where the `eleven-tts-*` models live — they are **not** accepted by `/audio/generations`. |
| Other audio (music, dialogue, dubbing, MiniMax TTS) | `POST /audio/generations` → `GET /audio/generations?task_id=` | `suno-v5`, `eleven-dialogue`, `eleven-isolator`, `eleven-dubbing`, `minimax-speech-*`, `kling-*` |
| Speech‑to‑text (transcription) | `POST /audio/generations` → `GET /audio/generations?task_id=` | `nemotron-3.5-transcribe`. Send `audio_url`; optional `timestamps` or `target_language` (not both). The result is text: `data.resultJson` is a JSON string — parse it and read `text` and `transcript_url` (the full JSON, with word timestamps and speakers when `timestamps` is `true`). $0.0025 per audio minute; up to 60 minutes / 200 MB per file. |
| Account balance | `GET /balance` | Your remaining credits (USD); free, read‑only |
| Voices & cloning | `GET /minimax/voices`, `POST /minimax/voice/clone` | List, clone or design custom voices (cloning is $15.80 per voice) |
| Model list | `GET /models` | OpenAI‑compatible, **no API key needed** — the authoritative list of ids you can call |

Full parameter reference: **[apimodels.app/docs](https://apimodels.app/docs)**.

## 7. Popular models

Every id below was checked against the live API. When in doubt,
`curl https://api.apimodels.app/v1/models` is the source of truth.

- **Image** — `nano-banana-3` (0.5K/1K $0.02, 2K $0.03, 4K $0.06, 8K 10880px $0.10 — 40.5%–70.6% below Google Official; native 4-ch RGBA transparent PNG, 3–6 layer split, binary `mask_url` inpainting & editable layered SVG), `gpt-image-2.6-flare` (from $0.01), `nano-banana-2-1` (from $0.022, 99.9% 30d success), `gemini-3-pro-image` ($0.03), `doubao-seedream-5-5`, `kling-image-4.0`, `flux-2-klein-4b` ($0.006)
- **Video** — `happywan` (Alibaba Wan 4.0, 2–45s single-pass native-audio video, up to 70 reference assets & 1080P video edit from $0.05/s), `grok-imagine-video-1.5-lite` (from $0.01/s, 50–64% below SpaceXSI list), `grok-imagine-video-1.5` (from $0.03/s, up to 7 ref images), `veo-3.1-fast-hd` ($0.08/clip, 90% below Google official), `veo-3.1-fast-fhd` ($0.088/clip), `veo-3.1` ($1.00/clip), `seedance-2.5` (4–30s, 50 refs, 1080p unlocked, 98.8% 30d success), `seedance-2.5-lite` ($2.50 flat 15s/30s 720p), `kling-4.0` & `kling-4.0-flash` ($0.094/s+, start-middle-end keyframes & `@subject`), `dreamina-seedance-2-0-mini` ($0.0225/s+, 99.9% 30d success), `seedance-2.0` (99.5% 30d success), `wan-3.0-video`, `minimax-h3-lite` (from $0.01/s), `ltx-2.5-fast`, `digital-human` ($0.01/s lip-sync)
- **LLM, OCR & SVG** — Claude Opus/Sonnet 5.5, GPT-6.2/6.1, Gemini 4, MiniMax M4, DeepSeek V4.1 Flash (99.9% 30d success), `unlimited-ocr-2` ($0.001/page PDF/image to Markdown), `unlimited-svg` ($0.01/image editable SVG)
- **Audio, Video Dubbing & Voice Cloning** — `seed-audio-1.5` (30-language video dubbing keeping BGM $0.0167/s, silent-video foley $0.025/s, stem splits $0.0015/s), `sparkvoice-1.0` ($0 free trial through 2026-12-31, $0 clone fee), `fish-s2.1-pro` (83 languages, 20 free clones, 99.6% 30d success), `seed-tts-3.0`, `eleven-tts-*` (on `/tts/stream`), `minimax-speech-2.8-hd`, `nemotron-3.5-transcribe`
- **Hosted MCP (Claude Code, Cursor, Codex, VS Code)** — `https://api.apimodels.app/mcp` (browser OAuth) or `npx -y apimodels-mcp install`

## 8. Response shape

Task‑based endpoints return:

```json
{ "code": 200, "msg": "success", "data": { /* ... */ } }
```

Async tasks return `data.taskId`; poll the matching `GET ...?task_id=<id>` until
`data.state` is `completed` (then read `data.resultUrls`) or `failed`.

Speech‑to‑text is the one task whose result is text rather than a file: on a
completed `nemotron-3.5-transcribe` task, `data.resultJson` is a JSON **string**
(`{"task", "text", "duration", "transcript_url"}`) — parse it once, as
`transcribe.*` does. `data.resultUrls[0]` is the same `transcript_url`.

The OpenAI‑compatible paths (`/chat/completions`, `/embeddings`, `/models`, and
`/images/generations` in synchronous mode) return OpenAI's own shapes instead.

**Generated files are kept for 30 days, then deleted.** Download anything you want to
keep — the result URL stops working after that.

## License

[MIT](./LICENSE) — use these examples freely in your own projects.

## Companion Open-Source Studio: CharaCraft (`4,479` MIT Assets + `/mcp`)

- **[CharaCraft — Open-Source 2D Anime & Western Comic AI Character Studio](https://github.com/stimQQ/characraft)** ([Live Studio](https://characraft.wqtfdmscd.workers.dev) · [Remote Streamable HTTP `/mcp`](https://characraft.wqtfdmscd.workers.dev/mcp) · [Zero-Dep Python Pipeline Gist](https://gist.github.com/stimQQ/ca03aa9c197128b1cbc0c0bb49aaaf0a)) — **4,479** MIT-licensed 2D anime & Western comic reference assets (1,000 3:2 turnaround sheets, 1,400 outfits across 96 silhouettes × 15 colorways, 640 multi-color portraits, and 1,439 multi-angle pose mannequins & depth maps) wired directly to **`doubao-seedream-5-5`** multi-reference synthesis and **`happywan`** motion video generation on `https://api.apimodels.app/v1`.

## Prompt libraries

Curated prompts, each shown next to the clip or image it actually produced:

- **[Stunning MiniMax H3 prompts](https://github.com/apimodels/stunning-minimax-h3-prompts)** — 222 video
  prompts (repo) · [browse with video](https://apimodels.app/minimax-h3-prompts)
- **[GPT Image 2 prompts](https://apimodels.app/gpt-image-2-prompts)** — 955 image
  prompts, browsable by category

## Links

- Website: https://apimodels.app
- CharaCraft Open-Source 2D Anime & Comic AI Character Studio (`4,479` MIT assets + `/mcp` server): https://github.com/stimQQ/characraft · https://characraft.wqtfdmscd.workers.dev
- Nano Banana 3 API Playground & Docs ($0.02–$0.10, RGBA PNG, Layer Split, `mask_url`, SVG): https://apimodels.app/models/nano-banana-3 · https://apimodels.app/access/nano-banana-3-api-pricing · https://apimodels.app/blog/nano-banana-3-deep-review
- HappyWan (Alibaba Wan 4.0) 45s Video Guide & 184 Prompts: https://apimodels.app/happywan-guide · https://apimodels.app/happywan-prompts
- Unified Multimodal API Overview: https://apimodels.app/unified-api
- 2026 AI Video API Price & Reliability Leaderboard: https://apimodels.app/compare/ai-video-api-pricing
- Kling 25-Model Suite Pricing, Playgrounds & 7 Batch Video Pipelines: https://apimodels.app/access/kling-api-pricing · https://apimodels.github.io/kling-4-0-studio-benchmarks/ · https://apimodels.app/blog/use-kling-without-subscription-pay-as-you-go
- Seedance 2.5 vs Kling 4.0 vs Grok Imagine Video 1.5 Guide: https://apimodels.app/blog/grok-imagine-vs-seedance-vs-kling
- Video API Benchmarks & n8n Templates Repo: https://github.com/apimodels/video-api-benchmarks
- Public 30-Day Measured Reliability: https://apimodels.app/reliability (`GET https://apimodels.app/api/v1/reliability`)
- API Docs: https://apimodels.app/docs
- Pricing: https://apimodels.app/pricing
- Console (create API keys): https://apimodels.app/console/api-keys
