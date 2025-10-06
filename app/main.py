# app/main.py
from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any, cast

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes import api_router
from app.core import errors as err_handlers
from app.core.config import get_settings
from app.core.logging import AccessLogMiddleware, setup_logging


def create_app() -> FastAPI:
    setup_logging()
    settings = get_settings()

    app = FastAPI(
        title=settings.openapi_title,
        summary=settings.openapi_summary,
        description=settings.openapi_description,
        version=settings.version,
        contact={"name": settings.contact_name, "email": settings.contact_email},
        license_info={"name": settings.license_name, "url": settings.license_url},
        docs_url=settings.docs_url,
        redoc_url=settings.redoc_url,
        openapi_url=settings.openapi_url,
    )

    app.add_middleware(AccessLogMiddleware)

    app.add_exception_handler(
        Exception,
        cast(
            Callable[[Request, Exception], Awaitable[Response]],
            err_handlers.unhandled_exception_handler,
        ),
    )
    app.add_exception_handler(
        StarletteHTTPException,
        cast(
            Callable[[Request, Exception], Awaitable[Response]], err_handlers.http_exception_handler
        ),
    )
    app.add_exception_handler(
        RequestValidationError,
        cast(
            Callable[[Request, Exception], Awaitable[Response]],
            err_handlers.validation_exception_handler,
        ),
    )

    app.include_router(api_router)

    def custom_openapi() -> dict[str, Any]:
        if app.openapi_schema:
            return app.openapi_schema
        schema = get_openapi(
            title=app.title,
            version=app.version,
            summary=app.summary,
            description=app.description,
            routes=app.routes,
            contact=app.contact,
            license_info=app.license_info,
        )
        schema.setdefault("info", {}).setdefault(
            "x-logo",
            {
                "url": "https://fastapi.tiangolo.com/img/logo-margin/logo-teal.png",
                "backgroundColor": "#FFFFFF",
            },
        )
        schema["tags"] = [
            {"name": "system", "description": "系统级接口：健康检查、版本信息"},
            {"name": "items", "description": "示例资源：创建与查询"},
        ]
        app.openapi_schema = schema
        return schema

    app.openapi = custom_openapi  # type: ignore[method-assign]

    return app


app = create_app()
