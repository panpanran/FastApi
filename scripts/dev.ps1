<#
用法（在项目根执行）：
  .\scripts\dev.ps1              # 全流程：依赖→lint→format check→mypy→pytest+coverage（并打开 HTML 报告）
  .\scripts\dev.ps1 -Fast        # 只跑 pytest（最快）
  .\scripts\dev.ps1 -Fix         # 自动修复：ruff --fix + black，然后再跑 mypy、pytest+coverage
#>

param(
    [switch]$Fast,
    [switch]$Fix
)

# 进入脚本所在目录的上层（项目根）
Set-Location (Split-Path -Parent $PSScriptRoot)

# 确保 uv 可用
$uv = Get-Command uv -ErrorAction SilentlyContinue
if (-not $uv) {
    Write-Host "uv 未找到，正在安装..." -ForegroundColor Yellow
    pip install uv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "安装 uv 失败。" -ForegroundColor Red
        exit 1
    }
}

# 让 Python/pytest 能导入 app.*
$env:PYTHONPATH = "."

# 快速模式：只跑测试
if ($Fast) {
    Write-Host "`n=== Pytest（快速模式） ===" -ForegroundColor Cyan
    uv run pytest -q
    exit $LASTEXITCODE
}

# 同步依赖（含 dev）
Write-Host "`n=== uv sync --dev ===" -ForegroundColor Cyan
uv sync --dev
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if ($Fix) {
    # 自动修复代码风格
    Write-Host "`n=== Ruff --fix ===" -ForegroundColor Cyan
    uv run ruff check . --fix
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Write-Host "`n=== Black format ===" -ForegroundColor Cyan
    uv run black .
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
else {
    # 仅检查，不修改文件
    Write-Host "`n=== Ruff check ===" -ForegroundColor Cyan
    uv run ruff check .
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Write-Host "`n=== Black check ===" -ForegroundColor Cyan
    uv run black --check .
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

# 类型检查
Write-Host "`n=== Mypy ===" -ForegroundColor Cyan
uv run mypy .
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 测试 + 覆盖率
Write-Host "`n=== Pytest + Coverage ===" -ForegroundColor Cyan
uv run coverage erase
uv run coverage run -m pytest
$code = $LASTEXITCODE
uv run coverage report -m

# 生成并打开 HTML 覆盖率（可选）
if (Test-Path .\htmlcov) { Remove-Item -Recurse -Force .\htmlcov }
uv run coverage html
if (Test-Path .\htmlcov\index.html) { Start-Process .\htmlcov\index.html }

exit $code
