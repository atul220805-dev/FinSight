import os
import httpx
from fastapi import HTTPException


def generate(prompt):
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise HTTPException(400, "Restart with start.bat and enter your Gemini key.")
    model = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    try:
        response = httpx.post(url, headers={"x-goog-api-key": key},
                              json={"contents": [{"role": "user", "parts": [{"text": prompt}]}]},
                              timeout=60, trust_env=False)
        if response.status_code == 429:
            raise HTTPException(429, "Gemini quota reached. Try later or select Excerpts only.")
        if response.status_code in (400, 401, 403, 404):
            raise HTTPException(502, "Check your Gemini key, project access and model availability.")
        response.raise_for_status()
        parts = response.json()["candidates"][0]["content"]["parts"]
        return "\n".join(p.get("text","") for p in parts if not p.get("thought"))
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError, AttributeError):
        raise HTTPException(502, "Gemini returned no usable response. Try Excerpts only.") from None
