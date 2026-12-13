"""Gemini OpenAI-compatible LLM client with dynamic model discovery and JSON retry."""

import json
import os
import re

from dotenv import load_dotenv
import httpx

from app.prompts import SYSTEM_PROMPT, build_user_prompt
from app.security import is_api_key_configured, sanitize_error_message

load_dotenv()

DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
REQUEST_TIMEOUT_SECONDS = 45.0

_cached_model: str | None = None


class LLMError(Exception):
    """Base error for LLM client failures."""


class MissingApiKeyError(LLMError):
    """Raised when LLM_API_KEY is missing or placeholder."""


class InvalidApiKeyError(LLMError):
    """Raised when the provider rejects the API key (401/403)."""


class UpstreamRateLimitError(LLMError):
    """Raised when the provider returns HTTP 429."""


class LLMTimeoutError(LLMError):
    """Raised when the provider request times out."""


class MalformedModelOutputError(LLMError):
    """Raised when the model fails to return valid structured JSON after retry."""


def get_config() -> tuple[str, str, str | None]:
    """Return (api_key, base_url, explicit_model_or_none)."""
    api_key = os.environ.get("LLM_API_KEY", "").strip()
    base_url = os.environ.get("LLM_BASE_URL", DEFAULT_BASE_URL).strip() or DEFAULT_BASE_URL
    if not base_url.endswith("/"):
        base_url += "/"
    model = os.environ.get("LLM_MODEL", "").strip() or None
    return api_key, base_url, model


def pick_best_flash_model(model_ids: list[str]) -> str:
    """Select a current fast free-tier Gemini Flash model from provider `/models` output."""
    cleaned = [m.split("/")[-1] for m in model_ids if m]
    preferred_prefixes = (
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-1.5-flash",
    )
    for prefix in preferred_prefixes:
        for mid in cleaned:
            if mid == prefix:
                return mid
        for mid in cleaned:
            if mid.startswith(prefix) and "lite" not in mid and "thinking" not in mid:
                return mid

    for mid in cleaned:
        if "gemini" in mid and "flash" in mid and "image" not in mid and "tts" not in mid:
            return mid

    if cleaned:
        return cleaned[0]
    raise LLMError("No models returned by the LLM provider.")


async def resolve_model(client: httpx.AsyncClient, api_key: str, base_url: str) -> str:
    """Return explicit LLM_MODEL or discover the best Flash model from `/models`."""
    global _cached_model
    explicit = os.environ.get("LLM_MODEL", "").strip()
    if explicit:
        return explicit
    if _cached_model:
        return _cached_model

    resp = await client.get(
        f"{base_url}models",
        headers={"Authorization": f"Bearer {api_key}"},
    )
    if resp.status_code in (401, 403):
        raise InvalidApiKeyError("The configured LLM_API_KEY was rejected by the provider.")
    if resp.status_code == 429:
        raise UpstreamRateLimitError("Provider rate limit reached while listing models.")
    if resp.status_code >= 400:
        raise LLMError(f"Failed to list models (HTTP {resp.status_code}).")

    payload = resp.json()
    ids = [item.get("id", "") for item in payload.get("data", []) if isinstance(item, dict)]
    _cached_model = pick_best_flash_model(ids)
    return _cached_model


def _strip_code_fences(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped)
        stripped = re.sub(r"\s*```$", "", stripped)
    return stripped.strip()


def parse_and_normalize_response(
    raw_text: str,
    requested_language: str,
    max_lines: int | None = None,
) -> dict:
    """Parse structured JSON from the LLM and normalize fields."""
    cleaned = _strip_code_fences(raw_text)
    data = json.loads(cleaned)
    if not isinstance(data, dict):
        raise ValueError("Response JSON must be an object.")
    if "fixed_code" not in data or not isinstance(data["fixed_code"], str) or not data["fixed_code"].strip():
        raise ValueError("Missing non-empty string field 'fixed_code'.")

    raw_errors = data.get("errors", [])
    if not isinstance(raw_errors, list):
        raise ValueError("Field 'errors' must be a list.")

    errors = []
    for err in raw_errors:
        if not isinstance(err, dict):
            continue
        line = err.get("line", 1)
        try:
            line = max(1, int(line))
        except (TypeError, ValueError):
            line = 1
        if max_lines is not None and max_lines >= 1:
            line = min(line, max_lines)
        col = err.get("column")
        if col is not None:
            try:
                col = max(1, int(col))
            except (TypeError, ValueError):
                col = None
        severity = str(err.get("severity", "error")).lower()
        if severity not in ("error", "warning"):
            severity = "error"
        errors.append(
            {
                "line": line,
                "column": col,
                "severity": severity,
                "message": str(err.get("message", "Issue detected")).strip() or "Issue detected",
                "fix": str(err.get("fix", "")).strip(),
            }
        )

    lang = str(data.get("language") or requested_language or "python").strip().lower()
    if lang == "auto":
        lang = "python"

    explanation = str(data.get("explanation", "")).strip() or "Analyzed and repaired the code."
    return {
        "language": lang,
        "errors": errors,
        "fixed_code": data["fixed_code"],
        "explanation": explanation,
    }


async def _call_chat_completion(
    client: httpx.AsyncClient,
    base_url: str,
    api_key: str,
    model: str,
    code: str,
    language: str,
) -> str:
    body = {
        "model": model,
        "temperature": 0.1,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(code, language)},
        ],
    }
    resp = await client.post(
        f"{base_url}chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json=body,
    )
    if resp.status_code in (401, 403):
        raise InvalidApiKeyError("Invalid LLM_API_KEY. Please verify your Gemini API key.")
    if resp.status_code == 429:
        raise UpstreamRateLimitError("Gemini API rate limit reached. Please wait a moment and retry.")
    if resp.status_code >= 400:
        raise LLMError(
            f"LLM provider error (HTTP {resp.status_code}): {sanitize_error_message(resp.text)}"
        )

    payload = resp.json()
    choices = payload.get("choices") or []
    if not choices:
        raise MalformedModelOutputError("Model returned an empty response.")
    return choices[0].get("message", {}).get("content", "")


async def analyze_and_fix(code: str, language: str = "auto") -> dict:
    """Analyze and fix `code` via Gemini OpenAI-compatible API, retrying once on invalid JSON."""
    api_key, base_url, _ = get_config()
    if not is_api_key_configured(api_key):
        raise MissingApiKeyError(
            "LLM_API_KEY is not configured. Add your Gemini API key to .env and restart."
        )

    max_lines = max(1, len(code.splitlines()))
    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
            model = await resolve_model(client, api_key, base_url)
            for attempt in range(2):
                raw_text = await _call_chat_completion(
                    client, base_url, api_key, model, code, language
                )
                try:
                    return parse_and_normalize_response(raw_text, language, max_lines=max_lines)
                except (json.JSONDecodeError, ValueError) as exc:
                    if attempt == 1:
                        raise MalformedModelOutputError(
                            "The model returned malformed JSON. Please try again."
                        ) from exc
    except httpx.TimeoutException as exc:
        raise LLMTimeoutError("Request to Gemini API timed out. Please try again.") from exc
    except httpx.RequestError as exc:
        raise LLMError(f"Could not reach LLM provider: {sanitize_error_message(str(exc))}") from exc

    raise MalformedModelOutputError("The model returned malformed JSON. Please try again.")
