# app/core/config.py
from __future__ import annotations

import os
from functools import lru_cache
from importlib.metadata import PackageNotFoundError, version as pkg_version

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _detect_version() -> str:
    """
    优先从已安装包的元数据里读版本；失败则读环境变量 APP_VERSION；
    最后兜底 '0.0.0-dev'。
    注意：如果你的 pyproject.toml 的 name 不是 'app'，把这里的 'app' 改掉。
    """
    try:
        return pkg_version("app")  # ← 如果包名不是 app，请改成你的包名
    except PackageNotFoundError:
        return os.getenv("APP_VERSION", "0.0.0-dev")


class Settings(BaseSettings):
    # —— 基础信息 ——
    app_name: str = Field(default="fastapi-mvp", description="应用名称")
    app_env: str = Field(default="dev", description="环境：dev/staging/prod")
    version: str = Field(default_factory=_detect_version, description="应用版本")

    # —— D5: OpenAPI / Docs 元信息 ——
    openapi_title: str = Field(default="FastAPI MVP API")
    openapi_summary: str = Field(default="Demo 服务的 OpenAPI 文档")
    openapi_description: str = Field(
        default=(
            "这是一个最小可运行的示例 API。\n\n"
            "- /health：健康检查\n"
            "- /version：版本信息\n"
            "- /items：Pydantic v2 示例"
        )
    )

    contact_name: str = Field(default="API Team")
    contact_email: str = Field(default="api@example.com")

    license_name: str = Field(default="MIT")
    license_url: str = Field(default="https://opensource.org/licenses/MIT")

    # 文档与 OpenAPI JSON 的访问路径（设为空字符串可禁用相应页面）
    docs_url: str = Field(default="/docs")  # Swagger UI
    redoc_url: str = Field(default="/redoc")  # ReDoc
    openapi_url: str = Field(default="/openapi.json")

    # —— 示例：以后可继续加数据库/Redis 等配置 ——
    # database_url: str = Field(default="sqlite:///./app.db")

    # pydantic-settings 配置：从 .env 读取、前缀 APP_
    model_config = SettingsConfigDict(
        env_file=".env",  # 在项目根目录寻找 .env
        env_file_encoding="utf-8",
        env_prefix="APP_",  # 例如 APP_APP_NAME=xxx → app_name
        extra="ignore",  # 忽略未声明的环境变量
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    给 FastAPI Depends 使用的全局单例 Settings。
    使用 lru_cache 确保只初始化一次。
    """
    return Settings()
