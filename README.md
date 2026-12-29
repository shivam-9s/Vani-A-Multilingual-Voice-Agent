<div align="center">

<a href="https://vani-support-shivam.onrender.com/"><img src="docs/vani-header.svg" width="100%" alt="VANI · Multilingual Voice Studio · English, Hindi and Hinglish"></a>

**Ask by voice or text. Switch languages. Pick up where you left off.**

[![Open VANI](https://img.shields.io/badge/Home-101A39?style=for-the-badge&logo=render&logoColor=7DF4FF)](https://vani-support-shivam.onrender.com/)
[![Start chat](https://img.shields.io/badge/Start_Chat-5444D9?style=for-the-badge)](https://vani-support-shivam.onrender.com/chat)
[![Account support](https://img.shields.io/badge/Account_Support-244B78?style=for-the-badge)](https://vani-support-shivam.onrender.com/account)
[![Swagger UI](https://img.shields.io/badge/API_Docs-10645E?style=for-the-badge&logo=swagger&logoColor=white)](https://vani-support-shivam.onrender.com/docs)

[![VANI checks](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions/workflows/vani-checks.yml/badge.svg?branch=main)](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions/workflows/vani-checks.yml)
[![Public demo checks](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions/workflows/live.yml/badge.svg?branch=main)](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions/workflows/live.yml)
[![Model evaluation](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions/workflows/catalog.yml/badge.svg?branch=main)](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions/workflows/catalog.yml)

[Voice Studio](#voice-studio) · [Features](#features) · [Architecture](#architecture) · [Quick start](#quick-start) · [API](#api) · [Results](#results) · [Configuration](#configuration)

</div>

## 🎙️ Try a conversation

VANI is a multilingual customer support assistant. It remembers the order you just mentioned, asks before cancelling it and lets you correct a misheard ID.

| Pick a language | Open a prefilled conversation |
|---|---|
| 🇬🇧 English | [Where is my order?](https://vani-support-shivam.onrender.com/chat?ask=Where%20is%20my%20order%3F) |
| 🇮🇳 हिन्दी | [मेरा ऑर्डर कहाँ है?](https://vani-support-shivam.onrender.com/chat?ask=मेरा%20ऑर्डर%20कहाँ%20है%3F) |
| 💬 Hinglish | [Mera order kaha hai?](https://vani-support-shivam.onrender.com/chat?ask=Mera%20order%20kaha%20hai%3F) |

> [!NOTE]
> **Public chat simulates orders.** Use fictional IDs. The [account portal](https://vani-support-shivam.onrender.com/account) requires a provisioned account and only shows orders belonging to that customer. No external merchant or payment processor is connected.

| You | VANI |
|---|---|
| Track order 20123 | Simulation · Order 20123 is processing. |
| Cancel it | Simulation · Cancel order 20123? Reply yes or no. |
| 0123 | Simulation · Cancel order 0123? Reply yes or no. |
| Yes | Simulation · Order 0123 cancelled. |

The leading zero stays intact. Order `20123` remains unchanged.

<a id="voice-studio"></a>
## 🎧 Voice Studio

[**Open voice settings ↗**](https://vani-support-shivam.onrender.com/chat?voice=1) · [**Start a text chat ↗**](https://vani-support-shivam.onrender.com/chat)

| 🎙️ Record a message | ✍️ Review the transcript | 🔊 Hear the reply |
|---|---|---|
| Choose **English (IN)** or **हिन्दी / Hinglish**, then tap the microphone. | Edit the text before sending. For an order like `0123`, check that the first zero is there. | Turn on **Read replies aloud** or select **Replay** on an individual answer. |

Prefer to see words as you speak? Select **Live dictation** in voice settings on a supported browser.

<a id="features"></a>
## ✨ Features

| | Capability | What you can do |
|---|---|---|
| 🎤 | [Voice input](https://vani-support-shivam.onrender.com/chat?voice=1) | Dictate in a supported browser or record a clip, edit the transcript and send it. |
| 🔊 | Spoken replies | Turn on read-aloud, replay a reply or stop playback. |
| 📦 | [Order tracking](https://vani-support-shivam.onrender.com/chat?ask=Track%20my%20order) | Track multiple sample orders independently and confirm or decline cancellation. |
| 📚 | [Bilingual help](https://vani-support-shivam.onrender.com/chat?ask=Refund%20policy) | Explore 47 topics covering returns, payments, delivery and account access. |
| 🔐 | Customer accounts | Search your own orders, cancel eligible purchases and request refund review. |
| 🎧 | Staff workspace | Assign cases, reply to customers, close requests and review service metrics. |
| 🌊 | Voice Studio | Explore the animated waveform, language previews and responsive layouts with reduced-motion support. |

<a id="architecture"></a>
## 🧭 Architecture

```mermaid
flowchart TD
    UI["React Voice Studio"] --> Text["Typed or dictated text"]
    UI --> Audio["Recorded clip"]
    Audio --> ASR["FFmpeg + Faster-Whisper"]
    ASR --> Review["Review transcript"]
    Review --> Text
    Text --> Chat["FastAPI assistant"]
    Chat --> NLP["Intent and entity extraction"]
    NLP --> State["Session dialogue · SQLite"]
    State --> Help["LangGraph help retrieval"]
    State --> Reply["Chat reply"]
    Help --> Reply
    Reply --> Speech["Browser speech synthesis"]
    UI --> Login["Authenticated support API"]
    Login --> DB["PostgreSQL · Orders and cases"]
```

| Layer | Technology | Source |
|---|---|---|
| 🖥️ Interface | React, Vite, Tailwind CSS, Canvas | [Voice Studio](frontend/src/Studio.jsx) |
| ⚡ API | Python, FastAPI, Uvicorn, Pydantic | [Server](backend/app.py) |
| 🧠 Intent prediction | Character TF-IDF, logistic regression, scikit-learn | [Inference](src/inference/runtime.py) |
| 🎙️ Speech | Faster-Whisper, FFmpeg, browser speech APIs | [Speech service](backend/services/speech_service.py) |
| 🔎 Knowledge | LangGraph, TF-IDF retrieval, optional Gemini sentence selection | [Retrieval](backend/services/knowledge.py) · [Help cards](backend/services/topics.tsv) |
| 🗄️ Data | SQLite, Neon PostgreSQL, Psycopg, Argon2 | [Account API](backend/api/support.py) · [Schema](migrations/001_support.sql) |
| 🚀 Delivery | Docker, Render, GitHub Actions, Playwright | [Dockerfile](Dockerfile) · [Workflows](.github/workflows) |

<a id="quick-start"></a>
## 🚀 Quick start

**With Docker** · Run from a terminal with Docker installed.

```sh
git clone https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent.git
cd Vani-A-Multilingual-Voice-Agent
docker build -t vani .
docker run --rm -p 8000:8000 vani
```

Open [Voice Studio](http://localhost:8000/) or [interactive API docs](http://localhost:8000/docs). Public chat runs without database credentials or a Gemini key.

<details>
<summary><strong>🛠️ Run React and FastAPI separately</strong></summary>

Install Python 3.11, Node.js 24 and FFmpeg. Make sure `ffmpeg` is on your PATH. From the cloned repository, create a virtual environment.

```sh
python -m venv .venv
```

| Shell | Activate |
|---|---|
| Windows PowerShell | `.\.venv\Scripts\Activate.ps1` |
| macOS / Linux | `source .venv/bin/activate` |

**Terminal 1 · Backend**

```sh
python -m pip install -r requirements.txt
python -m uvicorn backend.app:app --port 8000 --no-access-log
```

**Terminal 2 · Frontend**

```sh
cd frontend
npm ci
npm run dev
```

Open the URL printed by Vite. Microphone access requires HTTPS or localhost. The first recording may trigger a model download. Browser dictation and speech synthesis may use external services.

</details>

<a id="api"></a>
## 🔌 API

[Swagger UI](https://vani-support-shivam.onrender.com/docs) · [ReDoc](https://vani-support-shivam.onrender.com/redoc) · [OpenAPI JSON](https://vani-support-shivam.onrender.com/openapi.json) · [Health](https://vani-support-shivam.onrender.com/health) · [Text readiness](https://vani-support-shivam.onrender.com/ready) · [Model metrics](https://vani-support-shivam.onrender.com/metrics)

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/assistant` | Send a message and receive a reply, entities and predictions. |
| POST | `/speech-to-text` | Transcribe a clip with an optional language hint. |
| POST | `/assistant/audio` | Transcribe and process a recording in one request. |
| POST | `/predict` · `/extract` · `/knowledge` | Inspect intent, entities or a retrieved help card. |
| DELETE | `/session` | Reset the current simulation. |
| POST | `/support/login` · `/support/logout` | Start or end an authenticated session. |
| GET | `/support/orders` | Search owned orders with the optional `order_id` parameter. |
| POST | `/support/orders/{order_id}/cancel` | Confirm cancellation with the matching order ID. |
| GET / POST | `/support/cases` | List or create support requests. |
| POST | `/support/cases/{case_id}` | Assign or resolve a case as staff. |
| GET | `/support/analytics` | View staff-only request and case statistics. |

<details>
<summary><strong>🐍 Try a multi-turn session in Python</strong></summary>

```python
import secrets
import httpx

headers = {"X-Session-ID": secrets.token_hex(16)}
with httpx.Client(base_url="http://localhost:8000", headers=headers, timeout=60) as api:
    for text in ["Track ORD1345", "Cancel it", "No"]:
        reply = api.post("/assistant", json={"text": text})
        reply.raise_for_status()
        print(reply.json()["response"])
    api.delete("/session").raise_for_status()
```

Reuse the same 32-character lowercase hexadecimal session ID for follow-ups. Without it, requests are independent. Anonymous chat IDs do not authorize account access. Inactive simulations expire after 30 minutes and may reset when Render restarts.

</details>

<a id="results"></a>
## 📊 Evaluation

| Text model | Classes | Training examples | Test examples | Accuracy | Macro F1 |
|---|---:|---:|---:|---:|---:|
| **Deployed TF-IDF + logistic regression** | 7 | 1,038 | 260 | **94.62%** | **0.9416** |
| Experimental multilingual DistilBERT | 50 | 150 | 150 | 12.00% | 0.1203 |

The deployed model classified **246 of 260** text examples correctly. The models use different datasets and label sets. These scores measure text classification only. The 47 help topics are retrieved separately.

[Baseline test data](datasets/processed/test.csv) · [50-intent seed phrases](backend/services/intents.psv) · [Model evaluation run](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions/runs/52463092596) · [Browser and API checks](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions/runs/52471958921)

<details>
<summary><strong>🧪 Reproduce tests and model experiments</strong></summary>

```sh
python -m unittest discover -s tests -p test_vani.py -v
python -m scripts.benchmark_vani
```

- [PostgreSQL tests](tests/test_support.py) use a disposable database in CI. Never run them against customer data.
- [Public smoke tests](scripts/live_smoke.py) exercise mobile and desktop navigation, short conversations and synthetic audio. They do not estimate production capacity.
- **Speech benchmark** · The [initial Whisper tiny run](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions/runs/52463092596) used one synthetic clip per language. Word error rates were 25% for English, 100% for Hindi and 100% for Hinglish. This sample is too small to estimate performance for human speakers.
- For speech evaluation, install `jiwer` and run `python -m scripts.speech_benchmark evaluation.csv` with columns `lang,path,text`. Keep consented recordings and transcripts outside Git.
- The [catalog workflow](.github/workflows/catalog.yml) fine-tunes the last DistilBERT block and classification head. Held-out accuracy was 10% English, 10% Hindi and 16% Hinglish. To inspect the experiment, install `requirements-train.txt`, extract the workflow artifact into `catalog-model` and run `python -m scripts.load_catalog catalog-model "where is my order"`. Rerun the workflow if the artifact expired.

</details>

<a id="configuration"></a>
## ⚙️ Configuration

<details>
<summary><strong>🔧 Environment variables and deployment</strong></summary>

| Variable | Use |
|---|---|
| `VANI_WHISPER` | Model name or path. Local default is `base`, public service uses `tiny`. |
| `VANI_ENGINE` | Default `baseline`. The optional `distilbert` engine needs the matching local tokenizer, weights and label encoder in `models/intent_classifier`. |
| `VANI_DB` | Writable SQLite file for anonymous chat. |
| `VANI_ORIGINS` | Comma-separated list of trusted frontend origins. |
| `VITE_API_BASE_URL` | API base URL at frontend build time. Docker uses same-origin routing. |
| `VANI_DATABASE_URL` | Restricted PostgreSQL runtime connection string with TLS. |
| `VANI_ADMIN_URL` | Account provisioning only, kept in a trusted administrator terminal. |
| `GEMINI_API_KEY` · `VANI_GEMINI_MODEL` | Optional server-side selection of sentences from a public help card. Disabled in the public demo. |

For local DistilBERT training, install `requirements-train.txt` and run `python -m src.models.train_intent_classifier`. Checkpoints are selected on a validation subset of the training set.

Docker serves React and FastAPI together. Mount storage writable by UID 10001 at `/data` for persistent local sessions. Audio uploads are limited to 8 MiB and 60 seconds, with one transcription per worker. Render releases are manual.

</details>

<details>
<summary><strong>🔑 PostgreSQL and customer accounts</strong></summary>

1. Apply [001_support.sql](migrations/001_support.sql) as the owner of a dedicated PostgreSQL 17 database.
2. Create a restricted read/write role named `vani_runtime` and apply [002_runtime.sql](migrations/002_runtime.sql).
3. Give the API only the runtime connection string. Provision accounts from a separate administrator terminal.

```sh
python -m scripts.provision customer_name
python -m scripts.provision operator_name --staff
```

The commands prompt for passwords. There are no default accounts. Bearer tokens are held in memory and expire after 30 minutes. Cancellation requires an exact ID and a processing order. Refund requests open a review case. They do not transfer money.

Before serving real customers, connect the merchant order source, approve support policies, configure shared rate limiting, arrange staff coverage and set data retention rules. Keep credentials out of Git, browser bundles and logs.

</details>

---

<div align="center">

**Built by [Shivam Kumar](https://github.com/shivam-9s)**

[🌐 Homepage](https://vani-support-shivam.onrender.com/) · [🎙️ Start chat](https://vani-support-shivam.onrender.com/chat) · [🐛 Report an issue](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/issues) · [⚙️ GitHub Actions](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions)

</div>
