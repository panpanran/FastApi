# app/api/routes/health.py
from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.config import Settings, get_settings

router = APIRouter(tags=["system"])


class HealthOut(BaseModel):
    status: str
    env: str
    time: str


@router.get("/health", summary="健康检查", response_model=HealthOut)
def health(settings: Settings = Depends(get_settings)) -> HealthOut:
    return HealthOut(status="ok", env=settings.app_env, time=datetime.now(UTC).isoformat())


class VersionOut(BaseModel):
    version: str
    app: str
    env: str


@router.get("/version", summary="版本信息", response_model=VersionOut)
def version(settings: Settings = Depends(get_settings)) -> VersionOut:
    return VersionOut(version=settings.version, app=settings.app_name, env=settings.app_env)
