# ENGINEER AI — Version 0.2.0

Local-first bilingual (English/Khmer) Windows desktop workspace for structural and geotechnical engineering project records, preliminary deterministic calculations, and vendor-software integration planning.

## What's new in 0.2.0

- Preliminary RC rectangular beam flexural sizing: simplified ACI 318 and EN 1992-1-1 paths.
- Preliminary steel tension-member yielding/rupture checks: AISC 360 LRFD and EN 1993-1-1.
- Simplified drained Terzaghi strip-footing bearing capacity.
- Automated unit tests for calculation functions and adapter preflight.
- Isolated integration adapter scaffolds for Revit 2027.2, PLAXIS 3D 2025, CSI SAFE and ETABS.
- Detailed local integration architecture, compatibility gates and engineering limitations.

## Important engineering limitation

Version 0.2.0 is a development MVP, not a certified or complete structural/geotechnical design package. The calculation functions are preliminary and deliberately omit many mandatory checks. They must be checked against the project-adopted code edition, National Annex, official commentary, independent calculations and benchmark examples. Do not use the outputs as construction-ready design approval. Every project requires qualified engineering review.

## Windows development environment

- Windows 10/11 x64
- Python 3.12 recommended for the core application
- `uv`
- Visual Studio 2022 / C# tooling and .NET SDK 10.0.100 for the Revit 2027 add-in
- Installed Revit 2027.2, PLAXIS 3D 2025, CSI SAFE and ETABS for integration testing

```powershell
cd path\to\engineer_ai_mvp
uv sync --extra dev
uv run engineer-ai
```

Run tests and lint:

```powershell
uv run pytest
uv run ruff check src tests
```

Run example calculations:

```powershell
uv run python examples\run_calculations.py
```

Optional CSI COM dependency:

```powershell
uv sync --extra integrations
```

PLAXIS `plxscripting` is provided with/for the installed PLAXIS environment; configure it in an isolated worker environment after confirming the installed vendor version. Do not assume the core environment can import the vendor package.

## Software integration status

| Product | Configured target | Status |
|---|---|---|
| Revit | 2027.2 | Preflight scaffold only; .NET 10 add-in and IPC bridge are not yet implemented |
| PLAXIS | 3D 2025 | Remote scripting port preflight only; authenticated wrapper session not yet implemented |
| CSI SAFE | Installed version | Adapter scaffold only; no live COM/API attachment |
| CSI ETABS | Installed version | Adapter scaffold only; no live COM/API attachment |

See `docs/INTEGRATION_ARCHITECTURE.md` before connecting any application.

## Local data

SQLite database: `%LOCALAPPDATA%\ENGINEER_AI\engineer_ai.sqlite3`.
Back up this database and project files before upgrades or integration tests.
