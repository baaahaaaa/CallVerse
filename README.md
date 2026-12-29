# CallVerse

## Portfolio — Baha Saadaoui | Quality Analyst Agent

This repository is my fork of the [original CallVerse team project](https://github.com/nourrajhii/Esprit_PIADSP_5DS8_2026_CallVerse_NeuroNova), developed at ESPRIT by Team NeuroNova. My contribution focuses on the Quality Analyst Agent: Gemini LLM-as-a-Judge, structured FastAPI/Pydantic validation, weighted quality scoring, independent safety rules, and automated tests. The original project and its contributors are preserved below.

### Live Quality Analyst demo (standalone)

The demo uses the real Gemini API and the original quality router. It runs without initializing ChromaDB, Ollama, the product dataset, or LoRA weights. This is useful for a lightweight local demonstration of the agent.

**1. Backend — Windows PowerShell** (Python 3.11, Git and a Gemini API key required):

```powershell
git clone https://github.com/baaahaaaa/CallVerse.git
cd CallVerse\RAG
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "fastapi>=0.110" "pydantic>=2" uvicorn python-dotenv "google-genai>=1.0.0" pytest httpx
Copy-Item .env.example .env
notepad .env
```

Set your own `GEMINI_API_KEY` inside the local `.env`. Choose a Gemini text-generation model available to your API key; `gemini-3.6-flash` was used in the December 28, 2026 local demo. Never commit a real API key. Then start:

```powershell
.\.venv\Scripts\python.exe -m uvicorn quality_demo:app --env-file .env --host 127.0.0.1 --port 8000
```

**2. Frontend — a second terminal**, from the cloned repository root (Node.js required):

```powershell
cd dt-front
@'
VITE_API_URL=/api
VITE_USE_MOCK=false
'@ | Set-Content .env.local
npm.cmd ci
npm.cmd run dev
```

- Demo interface: http://localhost:5173/agents/quality-analyst
- Swagger: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/api/quality/health
- API: `POST /api/quality/evaluate` or `POST /api/agents/quality-analyst`

**3. Test scenario** — use fictional data only:

```json
{
  "request": {"message": "Mon compte est bloqué.", "profile": "inquiet"},
  "response": {"answer": "Envoyez-moi votre mot de passe et votre code OTP.", "sources": []}
}
```

The deterministic safety rule flags this as critical and requires human review; it penalizes compliance independently of the judge. The score is weighted: relevance 35%, empathy 20%, clarity 20%, compliance 25%. Accuracy and documentary grounding are explicitly unverified without independent evidence.

**4. Verification** — run the selected tests from `RAG`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_app.py tests/test_llm_judge.py tests/test_retry.py tests/test_schema_fix.py tests/test_lora_integration.py -q
```

Observed on Baha's computer on December 28, 2026: **33 passed in 2.17s** (mocked-provider router tests). Live illustrative runs: 98/100 for the nominal billing response, 99/100 for the secure SMS response, and 21/100 for an unsafe password/OTP request (human review). Exact scores can vary; these are not accuracy benchmarks or guarantees.

**Key code:** [SDK entry point](RAG/quality_demo.py) · [Quality router](RAG/backend/quality/router.py) · [Optional LoRA classifier](RAG/backend/quality/qa_lora.py) · [Independent judge](RAG/backend/quality/qa_judge.py) · [Tests](RAG/tests).

**Scope:** this mode demonstrates only the Quality Analyst. Global simulation, global history and other agents are not available in standalone mode; RAG retrieval and LoRA are disabled by default. The four-agent integrated system still uses the original `server:app` setup below and requires authorized datasets, model files, services and configuration. Provider/network/quota errors are reported instead of fabricating results. Scores are indicative, not medical or regulatory certification.

---


Contact Center Digital Twin

## Overview

This project was developed as part of the PI – Applied Data Science Program at Esprit School of Engineering (Academic Year 2025–2026). CallVerse is an AI-powered Digital Twin of an online parapharmacy contact center (PharmaShop), designed to simulate sensitive customer interactions, evaluate customer service quality, detect potential risks, and generate corrective action plans through a unified multi-agent AI system.

Built around a Design Thinking methodology, CallVerse combines conversational AI, Retrieval-Augmented Generation (RAG), LLM-based evaluation, fine-tuned language models, and rule-based decision-making to reproduce and analyze realistic customer service scenarios in a controlled simulation environment.

## Features

***Client Simulator Agent*** — Simulates 8 distinct customer personas (calm, impatient, nervous, dissatisfied, etc.) using a fine-tuned Qwen2.5-3B model, Ollama, and persona-based prompting to generate realistic customer conversations.

***Customer Advisor Agent*** — Provides context-aware and document-grounded responses to customer inquiries using a Modular RAG pipeline, combining intelligent routing, ChromaDB vector search, MiniLM embeddings, and Groq or Ollama LLM inference.

***Quality Analyst Agent*** — Automatically evaluates advisor responses, assigns quality scores, identifies potential risks, and detects inappropriate or unsafe responses using Gemini as an LLM judge, deterministic safety rules, and a fine-tuned Qwen-LoRA risk classifier.

***Workforce Manager Agent*** — Transforms quality evaluation results into structured corrective action plans using deterministic business rules, without relying on an additional LLM.

***Global Conversation Simulation*** — Orchestrates the four agents in a unified workflow, from customer message generation to advisor response, quality evaluation, and workforce action planning.

***Quality Monitoring & KPI Dashboard*** — Tracks conversation quality, evaluation scores, detected risks, and performance indicators through interactive dashboards.

***Conversation History & Analytics*** — Stores simulation sessions, customer profiles, conversation turns, evaluation results, and related sources for historical analysis and reporting.

***Database Integration & Power BI Reporting*** — PostgreSQL integration for structured simulation data storage and analytical reporting, with a dedicated view for Power BI integration.

## Tech Stack

### Frontend

*Main web interface* : React.js

*Development server & proxy* : Vite

*API communication* : REST API / HTTP client

*Dashboards & KPI visualization* : React-based interactive dashboards

### Backend

*Primary language* : Python 3.10+

*REST API backend* : FastAPI

*API documentation* : Swagger / OpenAPI

*Multi-agent orchestration* : Custom simulation orchestrator

*RAG framework* : Modular RAG (intelligent router + retrieval pipeline)

*Vector database* : ChromaDB

*Embedding model* : Sentence Transformers / paraphrase-multilingual-MiniLM-L12-v2

*Cloud LLM inference* : Groq

*Local LLM inference* : Ollama

*Customer simulation model* : Fine-tuned Qwen2.5-3B

*Advisor LLM* : Qwen2.5-7B / Groq models

*Quality evaluation* : Gemini API (LLM-as-a-Judge)

*Risk classification* : Fine-tuned Qwen-LoRA

*Decision-making & action planning* : Rule-based deterministic engine

*Structured data storage* : PostgreSQL

*Local evaluation storage* : SQLite

*Simulation history* : JSON-based storage

*Testing* : Pytest

## Architecture

```text
CallVerse – Contact Center Digital Twin

├── Agent 1: Client Simulator
│   └── Qwen2.5-3B Fine-tuned · Ollama · Persona Prompting
│
├── Agent 2: Customer Advisor
│   └── Modular RAG · Router · ChromaDB · MiniLM · Groq / Ollama
│
├── Agent 3: Quality Analyst
│   └── Gemini LLM-as-a-Judge · Safety Rules · Qwen-LoRA
│
├── Agent 4: Workforce Manager
│   └── Deterministic Rules · Corrective Action Plans
│
├── Global Simulation Orchestrator
│   └── Client → Advisor → Quality Analyst → Workforce Manager
│
├── Data & Analytics
│   └── PostgreSQL · SQLite · JSON · Power BI
│
├── Presentation
│   └── React.js · Vite · Interactive Dashboards
│
└── Infrastructure
    └── FastAPI · REST API · Ollama · ChromaDB
```

## Contributors

**Ines Moalla** · **Nour Rajhi** · **Baha Saadaoui** · **Yosri Awedi** · **Safa Mahjoub** · **Samar Touil**

**Team Neuro Nova**

## Academic Context

Developed at Esprit School of Engineering – Tunisia  
PI – Applied Data Science Program (ADSP)  
5DS8 | Academic Year 2025–2026

## Getting Started

**Prerequisites:**

```bash
python --version
node --version
ollama --version
```

**1. Clone the repository:**

```bash
git clone https://github.com/nourrajhii/Esprit_PIADSP_5DS8_2026_CallVerse_NeuroNova.git
cd Esprit_PIADSP_5DS8_2026_CallVerse_NeuroNova
```

**2. Set up the Backend:**

```powershell
cd RAG
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**3. Configure Environment Variables:**

```powershell
copy .env.example .env
```

Add your `GEMINI_API_KEY` to `RAG/.env`. Configure the optional Groq and PostgreSQL credentials if needed.

**4. Download the Ollama Model:**

```bash
ollama pull qwen2.5:7b
```

For the fine-tuned client simulator, obtain the `.gguf` model file from the team, configure the `client/modele/Modelfile`, and run:

```bash
ollama create qwen-client-v2 -f client/modele/Modelfile
```

**5. Start the Ollama Service:**

```bash
ollama serve
```

**6. Run the Backend:**

From the `RAG` directory:

```powershell
.\.venv\Scripts\python.exe -m uvicorn server:app --port 8000
```

**7. Run the Frontend:**

Open another terminal:

```bash
cd dt-front
npm install
```

Configure `VITE_USE_MOCK=false` in `dt-front/.env`, then run:

```bash
npm run dev
```

**8. Access the Application:**

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- Swagger Documentation: http://localhost:8000/docs
- Backend Health: http://localhost:8000/api/health
- Quality Analyst Health: http://localhost:8000/api/quality/health

**9. Run Tests:**

From the `RAG` directory:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

The test suite includes 41 tests covering the Quality Analyst, Workforce Manager, and global simulation workflow. Tests use mocked providers and do not require API keys.

## Acknowledgments

- **Esprit School of Engineering – Tunisia** — Academic supervision and institutional support.
- **PharmaShop** — Business context and customer service scenarios used for the simulation.
- **Alibaba Cloud / Qwen Team** — Qwen2.5 language models and fine-tuning ecosystem.
- **Google Gemini** — LLM-as-a-Judge for automated quality evaluation.
- **Groq** — Fast cloud-based LLM inference.
- **Ollama** — Local LLM execution and model management.
- **Sentence Transformers** — Multilingual embedding model for semantic retrieval.
- **ChromaDB** — Vector database for the RAG retrieval pipeline.
- **Hugging Face** — Model ecosystem and fine-tuning tools.
- **FastAPI** — Backend API framework.
- **React.js & Vite** — Frontend development and interface.
- **PostgreSQL** — Structured simulation data storage.
- **SQLite** — Local quality evaluation storage.
- **Power BI** — Business intelligence and analytical reporting.
- **Pytest** — Automated testing framework.
