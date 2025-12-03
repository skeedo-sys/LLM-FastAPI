# app/health.py
from fastapi import APIRouter, Response
from .config import settings
import httpx

router = APIRouter()

@router.get("/health/live")
async def liveness():
    return {"status": "alive"}

@router.get("/health/ready")
async def readiness():
    checks = {"ollama": "unknown", "serper": "unknown"}

    # Check Ollama
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{settings.OLLAMA_URL}/")
            checks["ollama"] = "ok" if r.status_code == 200 else "fail"
    except Exception:
        checks["ollama"] = "fail"

    # Check Serper (if key present)
    if settings.SERPER_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                r = await client.get(
                    "https://google.serper.dev/search",
                    params={"q": "test"},
                    headers={"X-API-KEY": settings.SERPER_API_KEY},
                )
                checks["serper"] = "ok" if r.status_code == 200 else "fail"
        except Exception:
            checks["serper"] = "fail"
    else:
        checks["serper"] = "disabled"

    status = 200 if all(v in ("ok", "disabled") for v in checks.values()) else 503
    return Response(content=str(checks), status_code=status)