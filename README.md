# VANI | Multilingual customer support demo

[Open the free demo](https://vani-support-shivam.onrender.com/chat) · [Account support](https://vani-support-shivam.onrender.com/account) · [Checks](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions)

VANI accepts text and short recordings in English, Hindi and Hinglish. Try “track my order”, then an ID such as “ORD1345”. To test cancellation, type “cancel ORD1345” and confirm or decline. Only a synthetic order in your session changes. Use sample data only.

## Run locally

Use Python 3.11 in a virtual environment, FFmpeg on PATH and Node 24. From the repository root run

```sh
python -m pip install -r requirements.txt httpx
python -m uvicorn backend.app:app --port 8000 --no-access-log
```

In another terminal run

```sh
cd frontend
npm ci
npm run dev
```

Open the local Vite URL. Microphone input requires localhost or HTTPS. The first voice request downloads Faster-Whisper base unless cached. Set VANI_WHISPER to another supported model name or local model directory. Optional spoken replies use the browser's available voices. Some browser voices use external services.

## Runtime

- The default text classifier fits a character TF-IDF logistic regression once per process using the training CSV. Seven classes, 1,038 training rows. The optional DistilBERT engine requires requirements-train.txt and matching trusted model, tokenizer and label encoder files in models/intent_classifier. Run python -m src.models.train_intent_classifier to train locally, then set VANI_ENGINE=distilbert. Training selects checkpoints on a validation subset drawn from train.csv.
- The dialogue layer handles simulated tracking and per-ID cancellation for numeric or alphanumeric IDs with digits and optional hyphens and retrieves short guidance by phrase from 47 bilingual help topics. These topics are independent of the classifier. The guidance is illustrative. The public chat never acts on an account. Signed-in operations use a separate support panel.
- Each browser page uses a random X-Session-ID of 32 lowercase hex characters. Send the same header on POST /assistant and POST /assistant/audio for follow-ups. Without it requests are independent. DELETE /session resets the demo. Session IDs are not authentication. SQLite stores the pending step, demo order state and language. After 30 minutes of inactivity the next chat purges expired rows.
- Set VANI_DB to a writable SQLite path and VANI_ORIGINS to a comma-separated list of trusted UI origins. Set VITE_API_BASE_URL at frontend build time or proxy /api to the backend with the prefix removed. Run a single backend instance with local persistent storage. Docker builds the React application and API together with same-origin routing. Mount a directory writable by UID 10001 at /data.
- GET /live checks the process. GET /ready checks text readiness. GET /metrics describes the active classifier. See /docs for request schemas. Audio is limited to 8 MiB and 60 seconds, with one transcription per worker. Configure body limits including chunked uploads, timeouts, TLS and rate limits at the proxy before public exposure.

## Verification

```sh
python -m unittest discover -s tests -p test_vani.py -v
python -m scripts.benchmark_vani
```

The local baseline scored 246/260 correct (94.62%, macro F1 0.9416) on the repository test CSV. This measures seven-class text prediction only. The audio route test decodes generated WAV data through FFmpeg and substitutes a deterministic recognizer. Evaluate actual recordings separately by language and speaker before release.

## Account support

Use a dedicated PostgreSQL 17 database. Apply migrations/001_support.sql as its owner. Create a restricted read/write role called vani_runtime and apply migrations/002_runtime.sql. Give the API only the TLS runtime connection string in VANI_DATABASE_URL. Use a separate trusted terminal with VANI_ADMIN_URL for provisioning. Never put owner credentials into the frontend, CI logs or public service.

```sh
python -m scripts.provision customer_name
python -m scripts.provision operator_name --staff
```

These commands prompt for a password. There are no default credentials. The UI keeps the bearer token in memory and sessions expire after 30 minutes. Customers see their own orders and cases. Cancellation requires typing the exact order ID and only changes a processing order in this database. Refunds open one review request per eligible order. There is no payout provider. Staff can assign a request to themselves, respond, close it and review process metrics. No external call centre is connected.

The public service uses a dedicated free Neon project. Its database starts without customer or staff records. Anonymous chat state is ephemeral on Render. Use fictional data. Before real traffic, connect an authoritative merchant order source, review account provisioning, configure shared rate limits, arrange support coverage and adopt a retention policy. Do not expose order data to prompts.

## Retrieval and evaluation

- The LangGraph help flow retrieves an illustrative bilingual help card with character TF-IDF. Uncertain matches return no source. POST /knowledge returns the card ID and score. For optional Gemini sentence selection, configure both GEMINI_API_KEY and VANI_GEMINI_MODEL on a server with an approved provider budget. Only the public card is sent. The original text remains available if the provider fails. The public demo has this integration off.
- Browser live dictation shows editable interim text in supported browsers. It may use a vendor service. For recorded clips choose English or Hindi/Hinglish first, review the transcript in the input box and press Send. They use Faster-Whisper tiny on the public service. Avoid sensitive recordings.
- backend/services/intents.psv contains 50 hand-authored rows. The columns are intent followed by three training phrases and three evaluation phrases, each in English, Hindi and Hinglish order. This small seed set is separate from the seven-class baseline.
- [Model evaluation run](https://github.com/shivam-9s/Vani-A-Multilingual-Voice-Agent/actions/runs/52463092596) fine-tuned the final DistilBERT block and classification head on 150 examples. On 150 other phrases it achieved 12% accuracy and 0.1203 macro F1. English and Hindi each scored 10% and Hinglish 16%. Keep this experiment offline. Download the workflow artifact into catalog-model, then use python -m scripts.load_catalog catalog-model "where is my order" with the training dependencies. The workflow can regenerate expired artifacts.
- Synthetic tiny-model WER on one eSpeak utterance per language was 25% English, 100% Hindi and 100% Hinglish. These are smoke results only. Use python -m scripts.speech_benchmark evaluation.csv with jiwer and local consented recordings. Required columns are lang, path and text. Keep recordings and transcripts outside Git. Collect diverse speakers and independent paraphrases before a release decision.
- Run the PostgreSQL CI job only on its isolated disposable database. The public smoke workflow checks the deployed site, mobile and desktop navigation, synthetic audio and eight short conversations. The sample is too small to estimate production capacity. Render deployments are manual to allow verification before publishing.
