$ErrorActionPreference = "Stop"

python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check .
python -m PyInstaller `
  --noconfirm `
  --clean `
  --windowed `
  --onefile `
  --name MiaowOps `
  --paths src `
  src/miaow_ops/app.py

Write-Host "Build complete: dist\MiaowOps.exe"

