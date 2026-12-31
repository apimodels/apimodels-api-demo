# APIMODELS — Официальные примеры API (Claude Code, Cursor, GPT-6, Gemini, Видео и 3D без зарубежной карты)

[![APIMODELS 30d Reliability](https://apimodels.app/api/v1/badge/overall.svg)](https://apimodels.app/reliability) [![Kling 4.5 Rate & Status](https://apimodels.app/api/v1/badge/kling-4.5.svg)](https://apimodels.app/models/kling-4.5) [![Seedance 2.0 Mini](https://apimodels.app/api/v1/badge/seedance-2.0-mini.svg)](https://apimodels.app/access/seedance-2-0-mini-fast-api) [![Nano Banana 3](https://apimodels.app/api/v1/badge/nano-banana-3.svg)](https://apimodels.app/models/nano-banana-3) [![GPT-6 Luna](https://apimodels.app/api/v1/badge/gpt-6-luna.svg)](https://apimodels.app/models/gpt-6-luna)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Русский портал](https://img.shields.io/badge/Сайт-apimodels.app%2Fru-F5FF60)](https://apimodels.app/ru)
[![Оплата USDT](https://img.shields.io/badge/Оплата-USDT%20BEP20%20%2F%20TRC20-26A17B)](https://apimodels.app/ru/access/claude-openai-gemini-api-usdt-russia-cis)
[![Документация](https://img.shields.io/badge/Docs-API%20Reference-blue)](https://apimodels.app/ru/docs/llm)

Готовые рабочие примеры для единого шлюза **[APIMODELS](https://apimodels.app/ru)** — один API-ключ и один бессрочный долларовый баланс для вызова **190+ моделей**: текстовых LLM (**Claude Opus/Sonnet 5.5**, **GPT-6.3 Astra / Sol**, **Gemini 4**, **Grok**, **DeepSeek**), генерации видео со звуком (**Kling 4.5**, **Seedance 2.6**, **Seedance 2.0 Mini**, **PixVerse V7**), прозрачной графики (**Nano Banana 3**, **Seedream 5.5**), озвучки и 3D-сеток (**Seed3D 3.0**, **Hunyuan 3D 3.6**, **Tripo H3.5**).

> English version: **[README.md](./README.md)** · 中文说明: **[README.zh-CN.md](./README.zh-CN.md)**

---

## Почему этот репозиторий полезен разработчикам из РФ, СНГ и Гонконга (`hkg1`)

1. **Прямой HTTPS без VPN и без ошибки `403 unsupported_country_region_territory`**: запросы к `https://api.apimodels.app` проходят напрямую с локальных машин (РФ, Казахстан, Беларусь, Армения, Грузия, Узбекистан, Гонконг) и из Serverless Edge-функций (`Vercel hkg1`, `Cloudflare Workers`). Включённый европейский VPN также не вызывает блокировку ключа.
2. **Прямое пополнение в USDT (`BEP-20` и `TRC-20`) от $10 без посредников**:
   - **BNB Chain (`BEP-20`)** — рекомендуется для пополнений на `$10–$100` (сетевой газ всего `~$0.10–$0.30`).
   - **Tron (`TRC-20`)**, **Alipay** и **Stripe** (для карт банков Казахстана, Армении, ЕС, Гонконга с автовыдачей PDF-инвойсов).
   - **Точное зачисление по сумме с копейками**: для пакета `$10` система назначает перевод `9.99 USDT` -> после подтверждения блока на баланс автоматически зачисляются полные **`$10.00 USD`** (при выводе с биржи учитывайте комиссию биржи, чтобы на адрес дошла ровно указанная сумма).
3. **Честная экономика без сгорающих подписок**: при регистрации начисляются бесплатные **`$0.20`**, баланс **никогда не сгорает**, а любые неуспешные вызовы (ошибки `HTTP 400`, таймауты или отказы автомодерации) тарифицируются по **`$0.00`**.

Подробные руководства на русском языке:
- **[Claude Code, Cursor, GPT-6 и видео-API из РФ и СНГ с оплатой USDT (BEP-20 / TRC-20)](https://apimodels.app/ru/access/claude-openai-gemini-api-usdt-russia-cis)**
- **[Как убрать ошибку 403 в n8n, Dify и Telegram-ботах на серверах в РФ, Беларуси и Гонконге](https://apimodels.app/ru/access/n8n-dify-telegram-bot-openai-claude-403-fix)**
- **[Kling 4.5, Seedance 2.6, Veo 3.1 Lite ($0.08), Suno и ElevenLabs без 5 подписок и виртуальных карт](https://apimodels.app/ru/access/kling-seedance-suno-elevenlabs-russia-usdt)**
- **[Сравнение OpenRouter (5.5% комиссия), рублёвых реселлеров и APIMODELS (0% ввод USDT + видео и 3D)](https://apimodels.app/ru/access/openrouter-proxy-multimodal-api-usdt-alternative)**
- **[Как исправить ошибку OpenAI `403 unsupported_country_region_territory` и блокировки Gemini](https://apimodels.app/ru/access/unsupported-country-region-territory-api-fix)**
- **[Настройка Claude Code за 3 минуты (`ANTHROPIC_BASE_URL`)](https://apimodels.app/ru/docs/claude-code)** · **[Cursor IDE + MCP](https://apimodels.app/ru/docs/cursor)** · **[n8n](https://apimodels.app/ru/docs/n8n)** · **[CC Switch в 1 клик](https://apimodels.app/ru/docs/cc-switch)**
- **[Шпаргалка в Teletype (`@apimodels`)](https://teletype.in/@apimodels/13ALBcSzzlC)** · **[Разбор экономики на VC.ru](https://vc.ru/id6230760/3356907-kak-my-perestali-teryat-160-mes-na-6-ii-podpiskah-i-virtualnyh-kartah-perehod-na-edinyi-api-s-oplatoi-v-usdt)** · **[Пайплайн 2D/3D/Видео/Аудио на DTF.ru](https://dtf.ru/id3586866/5499202-paiplain-indi-razrabotchika-2026-spraity-3d-glb-kling-45-veo-31-lite-suno-i-elevenlabs-za-usdt-bez-kart)** · **[Интерактивный тест пинга (Hugging Face)](https://huggingface.co/spaces/apimodels/AI-API-Region-403-Doctor-Claude-Code-USDT)**
- **Прикладные гайды на русском**: **[1 006 аниме-клипов Kling 4.5 + манга (DTF.ru)](https://dtf.ru/id3586866/5499228-analiz-anime-klipov-v-kling-4-5)** · **[Юнит-экономика 100 UGC-роликов за $30 (VC.ru)](https://vc.ru/id6230760/3356918-unit-ekonomika-ii-video-dlya-ugc-i-e-commerce)** · **[Живой SVG со слоями + 3D .glb для Blender (Teletype)](https://teletype.in/@apimodels/QvTFTMahscq)** · **[60с 2K таймлайн PixVerse V7 + Suno + разбор 6 ошибок API (Teletype)](https://teletype.in/@apimodels/26oI1air4Za)**
- **Линейки Seedance 2 и Kling в РФ за USDT**: **[Seedance 2.0 Mini ($0.0225/с), Fast 4K и 2.6 (Teletype)](https://teletype.in/@apimodels/feEwk8hl4vT)** · **[Kling 4.5 + Motion Control + Русский липсинк (Teletype)](https://teletype.in/@apimodels/OBtG040WpFg)** · **[Калькулятор видео и генератор сценариев (Hugging Face)](https://huggingface.co/spaces/apimodels/Seedance-2-Kling-4-5-Russia-USDT-Video-Studio)**

---

## 1. Диагностика сети и генерация конфигов одной командой (`0` зависимостей)

Запустите скрипт `python/region_403_doctor_and_router.py` (использует только стандартную библиотеку Python 3, `pip install` не нужен):

```bash
# Проверка прямого HTTPS-доступа к каталогу 190+ моделей и вывод конфигов ($0.00):
python3 python/region_403_doctor_and_router.py --check-network --print-configs

# Боевой smoke-тест сразу трёх провайдеров (Claude Sonnet 5.5 + GPT-6 Sol + Gemini 4 Carbon, <$0.002):
export APIMODELS_API_KEY="sk_ваш_ключ"
python3 python/region_403_doctor_and_router.py --smoke-test
```

---

## 2. Подключение Claude Code, Cursor и OpenAI Codex без подписки $20–$200/мес

### Claude Code (`~/.claude/settings.json`)
```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://api.apimodels.app",
    "ANTHROPIC_AUTH_TOKEN": "sk_ваш_ключ_apimodels",
    "ANTHROPIC_MODEL": "claude-opus-5-5"
  }
}
```
*(Важно: не добавляйте `/v1/messages` в конец `ANTHROPIC_BASE_URL` — Claude Code подставляет путь автоматически.)*

### Cursor IDE / Claude Desktop — Облачный OAuth MCP (`~/.cursor/mcp.json`)
```json
{
  "mcpServers": {
    "apimodels": {
      "url": "https://api.apimodels.app/mcp"
    }
  }
}
```

### OpenAI Codex CLI (`~/.codex/config.toml`)
```toml
model_provider = "apimodels"
model = "gpt-6-sol"

[model_providers.apimodels]
name = "APIMODELS"
base_url = "https://api.apimodels.app/v1"
env_key = "APIMODELS_API_KEY"
wire_api = "responses"
```

---

## 3. Что можно протестировать бесплатно сразу после регистрации на бонусные `$0.20`

| Скрипт в репозитории | Модель | Стоимость запуска | Укладывается в стартовые `$0.20`? |
|---|---|---|---|
| `python/region_403_doctor_and_router.py --smoke-test` | `claude-sonnet-5-5` + `gpt-6-sol` + `gemini-4-carbon` | `< $0.002` | **Да** |
| `python/telegram_multimodal_bot_stdlib.py` | Telegram-бот без зависимостей (`Claude 5.5` + `Nano Banana 3` + `VEO 3.1 Lite`) | `$0.02` фото / `$0.12` 8с видео со звуком | **Да** |
| `n8n/telegram-claude-veo-403-free-workflow.json` | Готовый JSON-шаблон для n8n (`Claude 5.5` + `VEO 3.1 Lite` 8с MP4) | `$0.12` за 8с видео со звуком | **Да** |
| `python/image-generation.py` | `nano-banana-3` (1K прозрачный RGBA PNG) | **`$0.02`** | **Да** |
| `python/seedance_2_0_mini_fast_batch_100.py --smoke-test` | `dreamina-seedance-2-0-mini` (5с 480p видео со звуком) | **`$0.1125`** (`seedance-2.0-mini` = `$0.14`) | **Да — полноценный MP4 со звуком** |
| `curl/text-to-speech.sh` | `eleven-tts-flash` | `~$0.004` | **Да** |
| `python/clean_rgba_to_3d_router.py` | `nano-banana-3` -> `seed3d-3.0` / `hunyuan-3d-3.6` / `tripo-3d` | от `$0.15` (после пополнения от `$10`) | Для пакета 3D пополните от `$10` |

---

## Открытая 2D Anime & Comic студия и MCP-сервер: CharaCraft (`4 479` MIT-ассетов)

- **[CharaCraft — Open-Source 2D Anime & Western Comic AI Character Studio](https://github.com/stimQQ/characraft)** ([Веб-студия без установки](https://characraft.wqtfdmscd.workers.dev) · [Удалённый Streamable HTTP `/mcp`](https://characraft.wqtfdmscd.workers.dev/mcp) · [Python 3 пайплайн без зависимостей](https://gist.github.com/stimQQ/ca03aa9c197128b1cbc0c0bb49aaaf0a)) — **4 479** открытых референсов под лицензией MIT (1 000 листов персонажей 3:2, 1 400 костюмов в 15 расцветках, 640 портретов и 1 439 3D-поз с картами глубины) с прямой интеграцией **`doubao-seedream-5-5`** и видеогенерации **`happywan`** через единый ключ APIMODELS.

Актуальный прайс-лист всех моделей: **[apimodels.app/ru/models](https://apimodels.app/ru/models)** · Статистика аптайма за 30 дней: **[apimodels.app/reliability](https://apimodels.app/reliability)**.
