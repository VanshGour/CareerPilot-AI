"""Groq LLM client setup and structured JSON completion helpers."""

import json
import os
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from fastapi import HTTPException
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is missing from .env")

client = Groq(api_key=GROQ_API_KEY)


def call_groq_json(
    prompt: str,
    *,
    system_prompt: Optional[str] = None,
    json_mode: bool = True,
    temperature: Optional[float] = None,
    max_completion_tokens: Optional[int] = None,
    empty_detail: str = "AI returned an empty response.",
    invalid_json_detail: str = "AI returned an invalid JSON response. Please try again.",
) -> Dict[str, Any]:
    """Invoke Groq chat completions and parse the response as a JSON dictionary."""
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    kwargs: Dict[str, Any] = {
        "model": MODEL,
        "messages": messages,
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    if temperature is not None:
        kwargs["temperature"] = temperature
    if max_completion_tokens is not None:
        kwargs["max_completion_tokens"] = max_completion_tokens

    response = client.chat.completions.create(**kwargs)
    content = response.choices[0].message.content

    if not content:
        raise HTTPException(status_code=502, detail=empty_detail)

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        raise HTTPException(status_code=502, detail=invalid_json_detail)
