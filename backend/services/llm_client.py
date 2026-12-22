"""Groq LLM client setup and structured JSON completion helpers with retries."""

import json
import os
import re
import time
from typing import Any, Callable, Dict, Optional, Type

from dotenv import load_dotenv
from fastapi import HTTPException
from groq import Groq
from pydantic import BaseModel, ValidationError

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is missing from .env")

client = Groq(api_key=GROQ_API_KEY)


def _extract_json_object(raw_text: str) -> Dict[str, Any]:
    """Parse a JSON object from raw LLM text, stripping markdown code fences if present."""
    cleaned = raw_text.strip()
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL | re.IGNORECASE)
    if fence_match:
        parsed = json.loads(fence_match.group(1))
        if isinstance(parsed, dict):
            return parsed

    brace_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if brace_match:
        parsed = json.loads(brace_match.group(0))
        if isinstance(parsed, dict):
            return parsed

    raise json.JSONDecodeError("Expected a JSON object from LLM response.", cleaned, 0)


def call_groq_json(
    prompt: str,
    *,
    system_prompt: Optional[str] = None,
    json_mode: bool = True,
    temperature: Optional[float] = 0.2,
    max_completion_tokens: Optional[int] = None,
    max_retries: int = 2,
    retry_delay_seconds: float = 0.4,
    response_model: Optional[Type[BaseModel]] = None,
    validator: Optional[Callable[[Dict[str, Any]], None]] = None,
    empty_detail: str = "AI returned an empty response.",
    invalid_json_detail: str = "AI returned an invalid JSON response. Please try again.",
) -> Dict[str, Any]:
    """
    Invoke Groq chat completions with JSON mode enforced and automatic retries.

    Retries on empty responses, malformed JSON, schema/validator errors, or
    transient API exceptions up to ``max_retries`` additional attempts.
    """
    base_system = system_prompt or "You are a helpful AI assistant. Return only valid JSON."
    if json_mode and "json" not in f"{base_system} {prompt}".lower():
        base_system = f"{base_system} Return valid JSON only."

    last_http_error: Optional[HTTPException] = None
    last_value_error: Optional[ValueError] = None

    for attempt in range(max_retries + 1):
        messages = [
            {"role": "system", "content": base_system},
            {"role": "user", "content": prompt},
        ]
        if attempt > 0:
            messages.append({
                "role": "system",
                "content": (
                    "Your previous output could not be parsed or failed schema validation. "
                    "Respond ONLY with a single raw JSON object matching the exact schema."
                ),
            })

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

        try:
            response = client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content if response.choices else None

            if not content or not content.strip():
                last_http_error = HTTPException(status_code=502, detail=empty_detail)
                continue

            data = _extract_json_object(content)

            if response_model is not None:
                response_model.model_validate(data)
            if validator is not None:
                validator(data)

            return data

        except HTTPException as http_err:
            last_http_error = http_err
        except json.JSONDecodeError:
            last_http_error = HTTPException(status_code=502, detail=invalid_json_detail)
        except (ValidationError, ValueError) as val_err:
            last_value_error = ValueError(str(val_err))
            last_http_error = HTTPException(status_code=502, detail=str(val_err))
        except Exception as err:
            last_http_error = HTTPException(status_code=502, detail=f"LLM request failed: {err}")

        if attempt < max_retries and retry_delay_seconds > 0:
            time.sleep(retry_delay_seconds * (attempt + 1))

    if last_value_error is not None and last_http_error is not None and last_http_error.detail == str(last_value_error):
        raise last_http_error
    if last_http_error is not None:
        raise last_http_error
    raise HTTPException(status_code=502, detail=invalid_json_detail)
