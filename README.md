# Indonesian claim verification

This research prototype breaks a claim into smaller questions, searches for supporting material, and returns sources alongside a model-generated assessment. It has a FastAPI backend, a Next.js dashboard, and a [desktop client](desktop_gui/app_gui.py).

## Follow a claim

1. Submit a claim to `POST /api/verify` or watch updates from `GET /api/verify/stream` in the [API](backend/app/main.py).
2. The [agent](backend/app/agent/react_agent.py) generates questions and gathers evidence through [web search](backend/app/rag/search_service.py) and the [local vector store](backend/app/rag/vector_store.py).
3. Inspect the evidence URLs and excerpts. The [response](backend/app/agent/models.py) includes a score and one of four tiers. The score is a model estimate. Check the original sources before relying on it.

## Run locally

Copy `.env.example` to `.env` in the repository root. Configure the provider in [settings](backend/app/config.py) and keep credentials local. For a local-only API, set `HOST=127.0.0.1`.

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_server.py
```

In a second terminal, start from the repository root.

```sh
cd frontend
npm ci
npm run dev
```

The dashboard [proxies API requests](frontend/next.config.mjs) to port 8000 by default. Set `BACKEND_API_URL` if the API runs elsewhere.

## Evaluation limits

The agent can return simulated responses when a provider is unavailable or a call fails. Exclude these responses from any live model evaluation.

The [eight sample claims](backend/app/evaluation/sample_claims.json) use three labels. The [legacy benchmark](backend/app/evaluation/benchmark.py) expects `status` and `confidence`, while the current result exposes `tier` and `truth_score`. The benchmark needs an updated scoring policy, including a separate way to represent insufficient evidence, before it can report meaningful metrics.

## Research reference

> 📄 **Rujukan Ilmiah**:  
> Rabiatul Adwiya, Achmad Arif Munaji, Airways Parlindungan Siahaan.  
> *"RANCANG BANGUN SISTEM DETEKSI HOAKS BERBASIS AGENTIC AI OTONOM"*,  
> **Jurnal Khatulistiwa Informatika**, Vol. 14 No. 1, Juni 2026, Hal. 6–13.  
> File paper: [`hoax.pdf`](./hoax.pdf)
