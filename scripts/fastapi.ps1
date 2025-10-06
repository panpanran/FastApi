
Set-Location "C:\Users\panpa\Notes\Project\Python\FastApi"

git init -b main
git config user.name "Ran Pan"
git config user.email "panpanr@gmail.com"

# 创建基础 pyproject / README
uv init --package fastapi-mvp

# 固定 Python 版本（示例 3.11；也可用 3.10/3.12）
uv python pin 3.12

# 创建并激活本地虚拟环境
uv venv
.\.venv\Scripts\Activate.ps1

# 运行依赖
uv add fastapi==0.115.* "uvicorn[standard]==0.30.*" pydantic==2.*

# 开发依赖（代码规范/测试/类型）
uv add --dev ruff==0.6.* black==24.* mypy==1.* pytest==8.* pytest-asyncio==0.23.*


New-Item -ItemType Directory -Path "app", "docs", "tests", "deploy", "experiments" -Force | Out-Null

@'
from fastapi import FastAPI

app = FastAPI(title="Hello FastAPI")

@app.get("/health")
async def health():
    return {"status": "ok"}
'@ | Set-Content -Encoding UTF8 .\app\main.py


@'
param(
  [Parameter(Mandatory=$true)]
  [ValidateSet("run","dev","lint","format","type","test")]
  [string]$t
)

switch ($t) {
  "run"    { uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 }
  "dev"    { uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 }
  "lint"   { uv run ruff check . }
  "format" { uv run ruff check . --fix; uv run black . }
  "type"   { uv run mypy app }
  "test"   { uv run pytest -q }
}
'@ | Set-Content -Encoding UTF8 .\scripts.ps1

@'
__pycache__/
*.pyc
.venv/
.pytest_cache/
.vscode/
.idea/
.DS_Store
'@ | Set-Content -Encoding UTF8 .\.gitignore


## 7）首次提交
git add .
git commit -m "chore: init fastapi project with uv, .venv, QA tools"

uv sync

uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
# 浏览 http://127.0.0.1:8000/health 看到 {"status":"ok"}

# uv
uv add structlog

irm http://127.0.0.1:8000/items -Method POST -Body @{ sku = 'x'; name = 'y'; price = 0; currency = 'CNY'; quantity = 0 } -ContentType 'application/json'


# D6

uv add --dev pytest pytest-asyncio coverage ruff black mypy types-requests types-python-dateutil

# 把 dev 依赖里的 ruff 升级到指定版本（示例 0.13.3，可用最新稳定）
uv add --dev ruff==0.13.3

# 按锁文件安装到项目环境
uv sync --dev

# 验证
uv run ruff --version

uv run python -c "import importlib.metadata as md; print(md.version('ruff'))"

# 升级到最新稳定版
uv pip install -U ruff

# 同步依赖（更新 uv.lock & 环境）
uv sync --dev

# 让 Python 能找到你的包
$env:PYTHONPATH = "."

# Ruff 检查 + 自动修复（老语法用命令行 --fix）
uv run ruff check . --fix

# Black 统一格式
uv run black .

# 类型检查
uv run mypy .
uv run pytest -q

# 覆盖率（如果之前是 0%，先确认 tests 下至少有 test_health.py 并能导入 app.main）
uv run coverage erase
uv run coverage run -m pytest
uv run coverage report -m

# uv 方案（推荐）
uv add --dev httpx
uv sync --dev

.\scripts\dev.ps1 -Fix

Set-Location C:\Users\panpa\Notes\Project\Python\FastApi\fastapi-mvp

# 1) 是否在 git 仓库里
git rev-parse --is-inside-work-tree

# 2) 看远程
git remote -v

# 3) 看当前分支与上游
git branch -vv

# 4) 最近提交（有没有 commit）
git log --oneline -n 3

git init
git add .
git commit -m "Change Readme.md"
git branch -M main
git remote add origin https://github.com/panpanran/FastApi.git
git push -u origin main