# VANI | Multilingual customer support demo

VANI accepts text and short recordings in English, Hindi and Hinglish. Try “track my order”, then “ORD12345”. To test cancellation, type “cancel ORD12345” and confirm or decline. Only a synthetic order in your session changes. Use sample data only.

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
- The dialogue layer handles tracking and cancellation of ORD12345 and retrieves short guidance by phrase from 47 bilingual help topics. These topics are independent of the classifier. The guidance is illustrative. No seller API, real accounts, agent transfer or real refund processing is connected.
- Each browser page uses a random X-Session-ID of 32 lowercase hex characters. Send the same header on POST /assistant and POST /assistant/audio for follow-ups. Without it requests are independent. DELETE /session resets the demo. Session IDs are not authentication. SQLite stores the pending step, demo order state and language. After 30 minutes of inactivity the next chat purges expired rows.
- Set VANI_DB to a writable SQLite path and VANI_ORIGINS to a comma-separated list of trusted UI origins. Set VITE_API_BASE_URL at frontend build time or proxy /api to the backend with the prefix removed. Run a single backend instance with local persistent storage. Docker builds the API only. Mount a directory writable by UID 10001 at /data.
- GET /live checks the process. GET /ready checks text readiness. GET /metrics describes the active classifier. See /docs for request schemas. Audio is limited to 8 MiB and 60 seconds, with one transcription per worker. Configure body limits including chunked uploads, timeouts, TLS and rate limits at the proxy before public exposure.

## Verification

```sh
python -m unittest discover -s tests -p test_vani.py -v
python -m scripts.benchmark_vani
```

The local baseline scored 246/260 correct (94.62%, macro F1 0.9416) on the repository test CSV. This measures seven-class text prediction only. The audio route test decodes generated WAV data through FFmpeg and substitutes a deterministic recognizer. Evaluate actual recordings separately by language and speaker before release.

## Release limits

Keep this deployment in demo mode. Before connecting real accounts, add authenticated ownership checks, durable transactional tools, audit trails, an approved knowledge base and privacy review. Test actual speech accuracy, accessibility, load, failure recovery and browser compatibility. Review any historical audio in Git before distributing a clone. No LLM, telephony or cloud account is required for this demo.
