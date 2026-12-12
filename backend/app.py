"""FastAPI backend for AI Code Error Finder, also serving the static frontend."""

import asyncio
from contextlib import asynccontextmanager
import logging
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from model.infer import fix_code, load_model

logger = logging.getLogger(__name__)

MAX_CODE_CHARS = 4000
INFERENCE_TIMEOUT_SECONDS = float(os.environ.get("INFERENCE_TIMEOUT_SECONDS", "30"))
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(ROOT_DIR, "frontend")

_model_loaded = False
_model_error: str | None = None


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global _model_loaded, _model_error
    try:
        load_model()
        _model_loaded = True
        _model_error = None
        logger.info("CodeT5 model loaded successfully.")
    except Exception as exc:
        _model_loaded = False
        _model_error = str(exc)
        logger.warning("Model not loaded at startup: %s", exc)
    yield


app = FastAPI(
    title="AI Code Error Finder API",
    description="Fix synthetic Python syntax errors and typos using fine-tuned CodeT5-small.",
    version="1.0.0",
    lifespan=lifespan,
)

allowed_origins = os.environ.get("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in allowed_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class FixRequest(BaseModel):
    code: str = Field(..., description="Python code snippet to analyze and fix.")


class FixResponse(BaseModel):
    fixed_code: str
    changed_lines: list[int]
    is_valid_python: bool
    explanation: str


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_loaded": _model_loaded,
        "model_error": _model_error,
    }


@app.post("/fix", response_model=FixResponse)
async def fix_endpoint(payload: FixRequest):
    code = payload.code
    if not code or not code.strip():
        raise HTTPException(status_code=400, detail="Code input cannot be empty.")
    if len(code) > MAX_CODE_CHARS:
        raise HTTPException(
            status_code=400,
            detail=f"Code input exceeds the {MAX_CODE_CHARS}-character limit.",
        )

    try:
        result = await asyncio.wait_for(
            asyncio.to_thread(fix_code, code),
            timeout=INFERENCE_TIMEOUT_SECONDS,
        )
        return FixResponse(**result)
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail=f"Model inference timed out after {int(INFERENCE_TIMEOUT_SECONDS)}s. Try a shorter snippet.",
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.exception("Inference failed")
        raise HTTPException(status_code=500, detail=f"Model inference failed: {exc}")


if os.path.isdir(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
