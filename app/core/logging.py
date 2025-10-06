# app/core/logging.py
from __future__ import annotations

import contextvars
import logging
import os
import sys
import time
import uuid
from collections.abc import Awaitable, Callable, Iterable
from typing import cast

import structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

trace_id_ctx: contextvars.ContextVar[str] = contextvars.ContextVar("trace_id", default="-")


def get_trace_id() -> str:
    return trace_id_ctx.get()


def setup_logging() -> None:
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()

    processors = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer(),
    ]
    structlog.configure(
        processors=cast(Iterable, processors),
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, log_level, logging.INFO)
        ),
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO), format="%(message)s", stream=sys.stdout
    )
    structlog.contextvars.bind_contextvars(trace_id=get_trace_id())


class AccessLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        logger = structlog.get_logger("access")
        start = time.perf_counter()

        incoming = request.headers.get("x-request-id")
        _tid = incoming or str(uuid.uuid4())
        token = trace_id_ctx.set(_tid)
        structlog.contextvars.bind_contextvars(trace_id=_tid)

        try:
            response = await call_next(request)
            status = response.status_code
            return response
        except Exception:
            logger.exception("unhandled_exception", method=request.method, path=request.url.path)
            raise
        finally:
            dur_ms = (time.perf_counter() - start) * 1000
            logger.info(
                "http_request",
                method=request.method,
                path=request.url.path,
                query=str(request.url.query) if request.url.query else None,
                status=locals().get("status", 500),
                duration_ms=round(dur_ms, 2),
                client=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
            )
            trace_id_ctx.reset(token)
            structlog.contextvars.bind_contextvars(trace_id="-")
