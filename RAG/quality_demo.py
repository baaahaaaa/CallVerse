"""Standalone live Quality Analyst demo for CallVerse.

Run from RAG with: python -m uvicorn quality_demo:app --port 8000
The integrated multi-agent application remains available as server:app.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from google import genai
from google.genai import types

# Load only the local configuration; environment variables take precedence.
load_dotenv(Path(__file__).with_name(".env"))
os.environ.setdefault("GEMINI_MODEL", "gemini-3.6-flash")

from backend.quality import router as qa


def ask_gemini_sdk(data: qa.EvaluationInput) -> qa.JudgeResponse:
    """Use the Gemini SDK, retaining the original judge prompt and schema."""
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise HTTPException(503, "GEMINI_API_KEY absente. Configure RAG/.env.")
    model = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
    content = {
        "request": data.request.model_dump(),
        "response": data.response.model_dump(),
        "reference_text": data.reference_text,
        "evaluation_note": "Ne pas évaluer l'exactitude sans preuve documentaire vérifiable.",
    }
    try:
        client = genai.Client(api_key=key)
        result = client.models.generate_content(
            model=model,
            contents=json.dumps(content, ensure_ascii=False),
            config=types.GenerateContentConfig(
                system_instruction=qa.SYSTEM_INSTRUCTION,
                temperature=0,
                response_mime_type="application/json",
            ),
        )
    except Exception as exc:
        # Fail closed: do not invent a score or disclose credentials.
        raise HTTPException(503, f"Erreur Gemini SDK : {type(exc).__name__}") from exc
    try:
        return qa.JudgeResponse.model_validate_json(result.text)
    except Exception as exc:
        raise HTTPException(502, "Réponse Gemini invalide.") from exc


# Isolated demo adapter; the original router's validation, weighted scoring,
# deterministic safety checks, and SQLite persistence remain unchanged.
qa.ask_gemini = ask_gemini_sdk
app = FastAPI(title="CallVerse - Quality Analyst Demo", version="1.0.0")
app.include_router(qa.router)
