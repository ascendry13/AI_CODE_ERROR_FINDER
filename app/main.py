"""FastAPI backend for AI Code Error Finder."""

import os

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.llm import (
    InvalidApiKeyError,
    LLMError,
    LLMTimeoutError,
    MalformedModelOutputError,
    MissingApiKeyError,
    UpstreamRateLimitError,
    analyze_and_fix,
    get_config,
)
from app.security import RateLimiter, get_client_ip, is_api_key_configured
from app.validators import changed_lines, validate_code

MAX_CODE_CHARS = 8000
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(ROOT_DIR, "static")

rate_limiter = RateLimiter(max_requests=20, window_seconds=60)

app = FastAPI(
    title="AI Code Error Finder",
    description="IDE-style multi-language code analyzer and fixer powered by Gemini.",
    version="2.0.0",
)

if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class FixRequest(BaseModel):
    code: str = Field(..., description="Source code snippet to analyze and fix.")
    language: str = Field("auto", description="Programming language or 'auto'.")


class ErrorItem(BaseModel):
    line: int
    column: int | None = None
    severity: str
    message: str
    fix: str


class ValidationResult(BaseModel):
    checked: bool
    valid: bool | None = None
    tool: str | None = None
    message: str


class FixResponse(BaseModel):
    language: str
    errors: list[ErrorItem]
    fixed_code: str
    explanation: str
    changed_lines: list[int]
    validation: ValidationResult


@app.get("/")
def serve_index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/health")
def health():
    api_key, _, explicit_model = get_config()
    return {
        "status": "ok",
        "api_key_configured": is_api_key_configured(api_key),
        "model": explicit_model or "auto (Gemini Flash)",
    }


@app.post("/fix", response_model=FixResponse)
async def fix_endpoint(payload: FixRequest, request: Request):
    client_ip = get_client_ip(request)
    if not rate_limiter.allow(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded (20 requests per minute). Please wait a moment.",
        )

    code = payload.code.replace("\r\n", "\n")
    if not code or not code.strip():
        raise HTTPException(status_code=400, detail="Code input cannot be empty.")
    if len(code) > MAX_CODE_CHARS:
        raise HTTPException(
            status_code=400,
            detail=f"Code input exceeds the {MAX_CODE_CHARS}-character limit.",
        )

    try:
        llm_result = await analyze_and_fix(code, payload.language)
    except MissingApiKeyError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except InvalidApiKeyError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except UpstreamRateLimitError as exc:
        raise HTTPException(status_code=429, detail=str(exc))
    except LLMTimeoutError as exc:
        raise HTTPException(status_code=504, detail=str(exc))
    except MalformedModelOutputError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    fixed_code = llm_result["fixed_code"]
    detected_lang = llm_result["language"]
    validation = validate_code(fixed_code, detected_lang)
    diff_lines = changed_lines(code, fixed_code)

    return FixResponse(
        language=detected_lang,
        errors=[ErrorItem(**e) for e in llm_result["errors"]],
        fixed_code=fixed_code,
        explanation=llm_result["explanation"],
        changed_lines=diff_lines,
        validation=ValidationResult(**validation),
    )
