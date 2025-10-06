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
