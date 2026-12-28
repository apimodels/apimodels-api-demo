# APIMODELS —— 官方 API 调用示例

[![APIMODELS 30d Reliability](https://apimodels.app/api/v1/badge/overall.svg)](https://apimodels.app/reliability) [![Kling 4.5 Rate & Status](https://apimodels.app/api/v1/badge/kling-4.5.svg)](https://apimodels.app/models/kling-4.5) [![Seedance 2.0 Mini](https://apimodels.app/api/v1/badge/seedance-2.0-mini.svg)](https://apimodels.app/access/seedance-2-0-mini-fast-api) [![Nano Banana 3](https://apimodels.app/api/v1/badge/nano-banana-3.svg)](https://apimodels.app/models/nano-banana-3) [![GPT-6 Luna](https://apimodels.app/api/v1/badge/gpt-6-luna.svg)](https://apimodels.app/models/gpt-6-luna)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Website](https://img.shields.io/badge/Website-apimodels.app-F5FF60)](https://apimodels.app)
[![Docs](https://img.shields.io/badge/Docs-API%20Reference-blue)](https://apimodels.app/zh/docs)

**[APIMODELS](https://apimodels.app)** 统一 API 的可运行调用示例 —— 一个 API Key、
一个兼容 OpenAI 的端点,即可调用**图片、视频、大模型、语音、向量**等各家模型
(GPT‑Image、Gemini、Grok、Seedance、Kling、VEO、Claude、ElevenLabs 等),
价格比直接调用各家官方**低 60–95%**。

> English: **[README.md](./README.md)**

本仓库**只包含公开 API 的调用代码**,不含任何密钥。API Key 由你自己在我们网站上生成。

---

## 1. 获取 API Key

1. 到 **[apimodels.app](https://apimodels.app)** 用 Google 或支付宝登录。用 Google 个人邮箱(如 Gmail、Outlook)
   或支付宝注册的新用户送 **$0.10 体验额度**,每人一次。
2. 进入 **控制台 → API Keys**,创建一个 Key。
3. 设为环境变量(所有示例都读它):

```bash
export APIMODELS_API_KEY="sk-你的key"
```

切勿把 Key 硬编码或提交到 git。本地使用请把 `.env.example` 复制为 `.env`。

## 2. 基础地址与鉴权

| | |
|---|---|
| **Base URL** | `https://api.apimodels.app/v1` |
| **鉴权头** | `Authorization: Bearer $APIMODELS_API_KEY` |
| **大模型/对话** | 兼容 OpenAI —— 把任意 OpenAI SDK 的 base_url 指到上面即可 |

## 3. 快速开始(cURL)

```bash
# 图片 —— size 写成 宽x高 且不带 callback_url,这一次调用就是同步的,
# 直接返回 OpenAI 结构: { "created": ..., "data": [ { "url": "https://..." } ] }
curl -X POST https://api.apimodels.app/v1/images/generations \
  -H "Authorization: Bearer $APIMODELS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{ "model": "gpt-image-2-lite", "prompt": "一只在咖啡店当咖啡师的小熊猫,影棚灯光", "size": "1024x1024", "response_format": "url" }'
```

## 4. $0.20 体验额度够跑哪些示例

新账号注册默认赠送 **$0.20** 体验金（同一 IP 每 48 小时限领一次）。除了音色复刻，本仓库每个示例单独都能免充值直接跑通：

| 示例 | 模型 | 单次花费 | $0.20 够吗 |
|---|---|---|---|
| `chat-*` | `claude-sonnet-4-6` | 不到 $0.001(按 token) | 够 |
| `embeddings.py` | `text-embedding-3-small` | 不到一分钱 | 够 |
| `text-to-speech.*` | `eleven-tts-flash` | 约 $0.004(触发最低计费) | 够 |
| `transcribe.*` | `nemotron-3.5-transcribe` | 每分钟音频 $0.0025 | 够(但要你自己的音频外链) |
| `image-generation.*` | `nano-banana-3` 1K | $0.02 | 够 |
| `seedance_2_0_mini_fast_batch_100.py --smoke-test` | `dreamina-seedance-2-0-mini`（5秒480p带音轨） | **$0.1125**（真人用 `seedance-2.0-mini` 为 **$0.14**） | **够 —— 完整跑通全模态有声视频** |
| `video-generation.*` | `veo-3.1-lite` | 每条 $0.08(固定价) | 够 |
| `voice-clone.sh` | MiniMax 音色复刻 | **每个音色一次性 $15.80** | **不够**,先充值 |

花钱之前有两件事值得先知道:

- **试用与跑量优先选 ≤$0.05/秒档位。** `dreamina-seedance-2-0-mini` 480p 仅 **$0.0225/秒**（5 秒 **$0.1125**，比 fal.ai 低 69%），BytePlus 官方直连 `seedance-2.0-mini` 480p 仅 **$0.028/秒**（官方 8 折，5 秒 **$0.14**，支持真人照片与 `asset://` 持久角色库），`seedance-2.0-fast` 480p 仅 **$0.050/秒**（官方 9 折，5 秒 $0.25）。详见 **[Seedance 2.0 Mini 与 Fast 批量 API 指南](https://apimodels.app/zh/access/seedance-2-0-mini-fast-api)**。
- **音色复刻是一口价 $15.80**,在复刻成功那一刻扣一次,不是按秒/按字计费。这是上游
  自定义音色费原样透传。跑 `curl/voice-clone.sh` 之前请先看文件开头的提示。

生成失败不扣费。实时价格见 **[apimodels.app/zh/pricing](https://apimodels.app/zh/pricing)**。

## 5. 仓库内容

| 目录 | 语言 | 示例 |
|---|---|---|
| [`curl/`](./curl) | Shell / cURL | 图片、图片编辑、视频(含轮询)、对话、语音合成、语音转文字、音色复刻、余额 |
| [`python/`](./python) | Python 3 | 图片、Nano Banana 3（透明底 PNG / 3–6 层拆图 / 局部遮罩 / 分层 SVG）、**Seedance 2.0 Mini (`$0.0225–$0.028/秒`) & Fast (`$0.050/秒`) 百条并发批量脚本 (`seedance_2_0_mini_fast_batch_100.py`)**、视频、对话(OpenAI SDK)、向量、TTS、语音转文字、余额 |
| [`node/`](./node) | Node.js (ESM) | 图片、视频、对话(OpenAI SDK)、TTS、语音转文字、余额 |

## 6. 覆盖的端点

| 能力 | 方法与路径 | 说明 |
|---|---|---|
| 图片生成 / 编辑 | `POST /images/generations` | 默认异步(返回 `data.taskId`,再轮询 `GET /images/generations?task_id=`)。`size` 传 `宽x高` 且不带 `callback_url` 时改为**同步**返回 OpenAI 结构。传 `image_url` / `image_urls` 即为编辑 |
| 视频生成 | `POST /video/generations` → `GET /video/generations?task_id=` | 异步,轮询取结果 |
| 对话 / 大模型 | `POST /chat/completions` | 兼容 OpenAI |
| 向量 Embedding | `POST /embeddings` | 兼容 OpenAI |
| 语音合成 TTS | `POST /tts/stream` | 流式返回音频字节。`eleven-tts-*` 系列只在这个端点上,`/audio/generations` **不收**这些名字 |
| 其它音频(音乐 / 对话 / 配音 / MiniMax TTS) | `POST /audio/generations` → `GET /audio/generations?task_id=` | `suno-v5`、`eleven-dialogue`、`eleven-isolator`、`eleven-dubbing`、`minimax-speech-*`、`kling-*` |
| 语音转文字(转写) | `POST /audio/generations` → `GET /audio/generations?task_id=` | `nemotron-3.5-transcribe`。传 `audio_url`;可选 `timestamps` 或 `target_language`(二者不能同用)。结果是文本:`data.resultJson` 是一个 JSON 字符串,解析后读 `text` 和 `transcript_url`(完整结果 JSON,`timestamps` 为 `true` 时带词级时间戳和说话人)。每分钟音频 $0.0025;单个文件最长 60 分钟、最大 200 MB |
| 账户余额 | `GET /balance` | 查询剩余额度(美元),免费、只读 |
| 音色与复刻 | `GET /minimax/voices`、`POST /minimax/voice/clone` | 列出 / 复刻 / 设计自定义音色(复刻每个音色 $15.80) |
| 模型列表 | `GET /models` | 兼容 OpenAI,**不需要 API Key** —— 能调通的模型名以它为准 |

完整参数见:**[apimodels.app/zh/docs](https://apimodels.app/zh/docs)**。

## 7. 热门模型

下面每个名字都在线上实测过。拿不准时,以
`curl https://api.apimodels.app/v1/models` 的返回为准。

- **图片** —— `nano-banana-3`（0.5K/1K $0.02、2K $0.03、4K $0.06、8K 10880px $0.10，比 Google 官方低 40.5%–70.6%；原生 4 通道透明底 PNG、3–6 层自动拆图、`mask_url` 局部遮罩与可编辑分层 SVG）、`gpt-image-2.6-flare`（$0.01 起）、`nano-banana-2-1`（$0.022 起，30 天 99.9%）、`gemini-3-pro-image`（$0.03）、`doubao-seedream-5-5`、`kling-image-4.0`、`flux-2-klein-4b`（$0.006）
- **视频** —— `happywan`（阿里万相 4.0，2–45 秒单次直出有声视频、70 参考素材与 1080P 视频编辑，$0.05/秒起）、`veo-3.1-fast-hd`（$0.08/条，比官方低 90%）、`veo-3.1-fast-fhd`（$0.088/条）、`veo-3.1`（$1.00/条）、`grok-imagine-video-1.5`（$0.03/秒起）、`dreamina-seedance-2-0-mini`（$0.0225/秒起，30 天 99.9%）、`seedance-2.5`（4–30 秒、50 素材引用，30 天 98.8%）、`seedance-2.0`（30 天 99.5%）、`kling-4.0`、`wan-3.0-video`、`minimax-h3-lite`（$0.01/秒起）、`ltx-2.5-fast`、`digital-human`（$0.01/秒对口型）
- **大模型、OCR 与 SVG** —— Claude Opus/Sonnet 5.5、GPT-6.2/6.1、Gemini 4、MiniMax M4、DeepSeek V4.1 Flash（30 天 99.9%）、`unlimited-ocr-2`（$0.001/页 PDF/图片转 Markdown）、`unlimited-svg`（$0.01/张可编辑 SVG）
- **语音与音色克隆** —— `sparkvoice-1.0`（2026-12-31 前免费、$0 克隆费）、`fish-s2.1-pro`（83 语种、20 免费克隆位，30 天 99.6%）、`seed-tts-3.0`、`eleven-tts-*`（走 `/tts/stream`）、`minimax-speech-2.8-hd`、`nemotron-3.5-transcribe`
- **托管 MCP（Claude Code / Cursor / Codex / VS Code）** —— `https://api.apimodels.app/mcp`（OAuth 登录）或 `npx -y apimodels-mcp install`

## 8. 返回结构

任务型端点返回:

```json
{ "code": 200, "msg": "success", "data": { /* ... */ } }
```

异步任务返回 `data.taskId`;轮询对应的 `GET ...?task_id=<id>`,直到 `data.state`
为 `completed`(读 `data.resultUrls`)或 `failed`。

语音转文字是唯一一种结果是文本而不是文件的任务:`nemotron-3.5-transcribe` 任务完成后,
`data.resultJson` 是一个 JSON **字符串**(`{"task", "text", "duration", "transcript_url"}`),
需要再解析一次,写法见 `transcribe.*`;`data.resultUrls[0]` 就是同一个 `transcript_url`。

兼容 OpenAI 的那几条路径(`/chat/completions`、`/embeddings`、`/models`,以及同步
模式下的 `/images/generations`)返回 OpenAI 自己的结构。

**生成结果保留 30 天,之后删除**,链接随之失效,要留的请及时下载或转存。

## 许可证

[MIT](./LICENSE) —— 可自由用于你自己的项目。

## 提示词库

每条提示词都配了它实际产出的成片或成图:

- **[Stunning MiniMax H3 提示词](https://github.com/apimodels/stunning-minimax-h3-prompts)** —— 222 条视频
  提示词(仓库)· [配视频浏览](https://apimodels.app/minimax-h3-prompts)
- **[GPT Image 2 提示词](https://apimodels.app/gpt-image-2-prompts)** —— 955 条图像
  提示词,按类目浏览

## 链接

- 官网：https://apimodels.app
- Nano Banana 3 在线体验、逐档比价与 6 组真机测评：https://apimodels.app/zh/models/nano-banana-3 · https://apimodels.app/zh/access/nano-banana-3-api-pricing · https://apimodels.app/zh/blog/nano-banana-3-deep-review
- HappyWan（万相 4.0）45 秒工程指南与 184 案例库：https://apimodels.app/zh/happywan-guide · https://apimodels.app/zh/happywan-prompts
- 统一多模态 API 总览：https://apimodels.app/zh/unified-api
- 2026 AI 视频 API 实时比价与排行榜：https://apimodels.app/zh/compare/ai-video-api-pricing
- 视频 API 实测基准与 n8n 模板仓：https://github.com/apimodels/video-api-benchmarks
- 近 30 天公开成功率：https://apimodels.app/zh/reliability（`GET https://apimodels.app/api/v1/reliability`）
- API 文档：https://apimodels.app/zh/docs
- 价格：https://apimodels.app/zh/pricing
- 控制台（创建 API Key）：https://apimodels.app/zh/console/api-keys
