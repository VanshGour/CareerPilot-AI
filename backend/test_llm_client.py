"""Unit tests verifying Groq JSON mode enforcement, fence stripping, and retry behavior."""

import os
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException

os.environ.setdefault("GROQ_API_KEY", "test-ci-dummy-key")

from services import llm_client  # noqa: E402


def _mock_completion(content: str):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
    )


def test_json_mode_enforced_and_valid_response():
    """Verify response_format json_object is passed and valid JSON parses cleanly."""
    with patch.object(
        llm_client.client.chat.completions,
        "create",
        return_value=_mock_completion('{"match_score": 88}'),
    ) as mock_create:
        result = llm_client.call_groq_json("Analyze resume", retry_delay_seconds=0)

    assert result == {"match_score": 88}
    assert mock_create.call_count == 1
    assert mock_create.call_args.kwargs["response_format"] == {"type": "json_object"}


def test_strips_markdown_code_fences():
    """Verify JSON wrapped in markdown fences is sanitized and parsed cleanly."""
    wrapped = 'Here is the result:\n```json\n{"ats_score": 91}\n```'
    with patch.object(
        llm_client.client.chat.completions,
        "create",
        return_value=_mock_completion(wrapped),
    ):
        result = llm_client.call_groq_json("Check ATS", retry_delay_seconds=0)

    assert result == {"ats_score": 91}


def test_retries_on_invalid_json_then_succeeds():
    """Verify malformed JSON triggers retry with correction prompt and succeeds on attempt 2."""
    with patch.object(
        llm_client.client.chat.completions,
        "create",
        side_effect=[
            _mock_completion("not valid json"),
            _mock_completion('{"status": "recovered"}'),
        ],
    ) as mock_create:
        result = llm_client.call_groq_json("Return JSON", max_retries=2, retry_delay_seconds=0)

    assert result == {"status": "recovered"}
    assert mock_create.call_count == 2


def test_retries_on_validator_failure_then_succeeds():
    """Verify schema/validator failures trigger automatic retry until valid payload arrives."""
    def require_five(data: dict) -> None:
        if len(data.get("items", [])) != 5:
            raise ValueError("Expected 5 items")

    with patch.object(
        llm_client.client.chat.completions,
        "create",
        side_effect=[
            _mock_completion('{"items": [1, 2]}'),
            _mock_completion('{"items": [1, 2, 3, 4, 5]}'),
        ],
    ) as mock_create:
        result = llm_client.call_groq_json(
            "Generate 5 items",
            max_retries=2,
            retry_delay_seconds=0,
            validator=require_five,
        )

    assert len(result["items"]) == 5
    assert mock_create.call_count == 2


def test_raises_502_after_exhausting_retries():
    """Verify HTTP 502 is raised when all retry attempts fail."""
    with patch.object(
        llm_client.client.chat.completions,
        "create",
        side_effect=[
            _mock_completion("bad 1"),
            _mock_completion("bad 2"),
            _mock_completion("bad 3"),
        ],
    ) as mock_create:
        try:
            llm_client.call_groq_json("Return JSON", max_retries=2, retry_delay_seconds=0)
            assert False, "Expected HTTPException"
        except HTTPException as exc:
            assert exc.status_code == 502
            assert mock_create.call_count == 3


if __name__ == "__main__":
    test_json_mode_enforced_and_valid_response()
    test_strips_markdown_code_fences()
    test_retries_on_invalid_json_then_succeeds()
    test_retries_on_validator_failure_then_succeeds()
    test_raises_502_after_exhausting_retries()
    print("All 5 Groq JSON mode & retry tests passed!")
