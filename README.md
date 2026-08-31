# Miaow Ops

Miaow Ops is a Windows-first Amazon daily operations manager built with Python and PySide6.
The first MVP runs locally and ships with demo data, so it can be evaluated without credentials.

## MVP features

- Daily dashboard for sales, orders, ad spend, ACOS, and open risks
- Listing performance table with UTF-8 CSV import and export
- Alerts for low inventory, high ACOS, and high advertising dependency
- Persistent local task list backed by SQLite
- Automated unit tests, GitHub Actions checks, and a Windows build workflow

## Run locally

Python 3.11 or newer is required.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m miaow_ops
```

Application data is saved to `%USERPROFILE%\.miaow-ops\miaow_ops.db`.

## CSV format

Imports require `store,asin,sku,title,sales,ad_sales,ad_spend,orders,inventory`. Amounts are
decimal numbers and orders/inventory are integers. Exports use UTF-8 with BOM for Excel.

## Quality checks

```powershell
pytest
ruff check .
```

## Build for Windows

```powershell
.\scripts\build-windows.ps1
```

The executable is written to `dist\MiaowOps.exe`. Windows builds are also smoke-tested in CI.

## Architecture

- `src/miaow_ops/ui.py`: PySide6 desktop interface
- `src/miaow_ops/services.py`: metrics, risk evaluation, and CSV boundaries
- `src/miaow_ops/repository.py`: local SQLite task persistence
- `src/miaow_ops/sample_data.py`: credential-free evaluation dataset

The UI is isolated from data providers, so a future Amazon or Lingxing adapter can return
`ListingMetric` records without changing dashboard and risk logic.

## Current limitations

- Imported metrics are not yet persisted between restarts.
- New tasks use default owner and due-date values in this MVP.
- Amazon and Lingxing integrations are deferred until credentials and field mappings are agreed.
