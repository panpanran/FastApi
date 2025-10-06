# app/core/errors.py
from __future__ import annotations

from typing import Any  # ← 补上这行

import structlog
from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


def error_payload(
    code: str,
    message: str,
    *,
    status: int,
    details: dict[str, Any] | None = None,
    request: Request | None = None,
) -> JSONResponse:
    trace_id = request.headers.get("x-request-id") if request else None
    body = {
        "error": {"code": code, "message": message, "details": details or {}},
        "trace_id": trace_id,
    }
    # ★ 关键修改：先编码，避免 Decimal/UUID/datetime 等报错
    return JSONResponse(status_code=status, content=jsonable_encoder(body))


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    structlog.get_logger("error").warning(
        "http_exception", status=exc.status_code, detail=str(exc.detail), path=request.url.path
    )
    return error_payload(
        code=f"HTTP_{exc.status_code}",
        message=str(exc.detail),
        status=exc.status_code,
        request=request,
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    structlog.get_logger("error").info(
        "validation_error", errors=exc.errors(), path=request.url.path
    )
    return error_payload(
        code="VALIDATION_ERROR",
        message="请求参数校验失败",
        status=422,
        details={"errors": exc.errors()},
        request=request,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    structlog.get_logger("error").exception("unhandled_exception", path=request.url.path)
    return error_payload(
        code="INTERNAL_ERROR", message="服务器开小差了，请稍后重试", status=500, request=request
    )
