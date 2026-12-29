from __future__ import annotations

import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from google import genai
from google.genai import types
from google.genai.errors import ServerError

load_dotenv(Path(__file__).with_name(".env"))

os.environ.setdefault("GEMINI_MODEL", "gemini-3.6-flash")

from backend.quality import router as qa


def ask_gemini_sdk(data: qa.EvaluationInput) -> qa.JudgeResponse:

    key = os.getenv("GEMINI_API_KEY")

    if not key:
        raise HTTPException(503, "GEMINI_API_KEY absente.")

    model = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")

    content = {
        "request": data.request.model_dump(),
        "response": data.response.model_dump(),
        "reference_text": data.reference_text,
        "evaluation_note": (
            "Ne pas evaluer l'exactitude sans preuve documentaire."
        ),
    }

    for attempt in range(3):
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

            break

        except ServerError as exc:
            code = getattr(exc, "code", None)

            print(f"Gemini HTTP {code} - tentative {attempt + 1}/3")

            if attempt == 2 or code not in (500, 502, 503, 504):
                raise HTTPException(
                    503,
                    f"Gemini indisponible (HTTP {code})"
                ) from exc

            time.sleep(2 ** (attempt + 1))

        except Exception as exc:
            raise HTTPException(
                503,
                f"Erreur Gemini SDK : {type(exc).__name__}"
            ) from exc

    try:
        return qa.JudgeResponse.model_validate_json(result.text)

    except Exception as exc:
        raise HTTPException(
            502,
            "Reponse Gemini invalide."
        ) from exc


qa.ask_gemini = ask_gemini_sdk

app = FastAPI(
    title="CallVerse - Quality Analyst Demo",
    version="1.0.0"
)

app.include_router(qa.router)