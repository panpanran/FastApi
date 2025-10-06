# FastAPI MVP

[![CI](https://github.com/panpanran/FastApi/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/panpanran/FastApi/actions/workflows/ci.yml)

最小可用的 FastAPI 项目骨架：环境由 **uv** 管理，质量门包含 **ruff / black / mypy / pytest + coverage**，并提供一键 PowerShell 脚本。

---

## 运行应用（本地）

```powershell
# 进入项目根
Set-Location C:\path\to\fastapi-mvp

# 同步依赖（含 dev）
uv sync --dev

# 运行开发服务器
uv run uvicorn app.main:app --reload --port 8000
