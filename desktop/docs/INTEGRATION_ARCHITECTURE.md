# ENGINEER AI 0.2 — local software integration plan

## System topology

```text
┌──────────────────────────────────────────────────────────────┐
│ ENGINEER AI desktop (PySide6 / Python 3.12)                  │
│ UI · project store · deterministic calculations · reports  │
└───────────────┬──────────────────────┬───────────────────────┘
                │ localhost IPC/HTTP   │ subprocess / COM
        ┌───────▼────────┐      ┌──────▼──────────────────┐
        │ Revit bridge   │      │ PLAXIS / CSI adapters   │
        │ C# .NET 10     │      │ Python wrapper / COM    │
        │ In-process API │      │ Vendor processes       │
        └───────┬────────┘      └──────────┬───────────────┘
                │                          │
        ┌───────▼────────┐      ┌──────────▼───────────────┐
        │ Revit 2027.2   │      │ PLAXIS 3D 2025          │
        │ Revit API      │      │ CSI SAFE / ETABS        │
        └────────────────┘      └──────────────────────────┘
```

All integration traffic is local by default. The Python core must not load vendor .NET assemblies or call Revit API objects directly. Vendor-specific adapters translate to/from a versioned, vendor-neutral JSON exchange contract.

## Revit 2027.2

- Revit 2027 uses the .NET 10 runtime. Build the in-process add-in against the installed Revit 2027.2 API assemblies and .NET SDK 10.0.100 or a compatible later 10.0 SDK.
- The Revit API is in-process and single-threaded. API access must occur only at valid Revit API entry points on Revit's main thread. For requests originating from ENGINEER AI, queue work and trigger an `ExternalEvent`; do not execute Revit API calls on an HTTP worker thread.
- Recommended bridge: C# `IExternalApplication` starts a loopback-only named-pipe or HTTP listener; request handler validates the schema and queues an operation; `ExternalEvent` executes it; response is serialized back to Python.
- Start read-only: document identity, selected element IDs, structural framing/columns/floors/foundations, levels, materials, units, analytical model metadata. Add write operations only after explicit user confirmation, transaction rollback tests, and a model backup.
- The Revit add-in is a separate .NET project under `integrations/revit_addin/`. It is not built by the Python `uv sync` command.

## PLAXIS 3D 2025

- Use Bentley's PLAXIS Remote Scripting server and Bentley `plxscripting` wrapper. The server is configured/enabled in PLAXIS; host, Input port, Output port, and password are local configuration values, not source-code constants.
- Keep PLAXIS scripting dependencies isolated from the main Python environment if the bundled Python/runtime or wrapper dependencies conflict. A dedicated `uv` environment or subprocess worker is preferred.
- Separate Input and Output sessions. First milestone: connect, identify project/version, read model summary, phases, materials and selected results. Next: create a copy of the project and build geometry/materials/stages in the copy. Calculation execution and result export require explicit user approval.
- Never overwrite the only copy of a PLAXIS project. Store source file hash, software version, scripting parameters, run log, phase status and exported result metadata.

## CSI SAFE and ETABS

- Use CSI's documented OAPI/API (COM/.NET depending on installed product version) through an isolated Windows adapter. Python can use `pywin32` for COM automation; alternatively a small C# bridge can consume the vendor .NET API.
- Attach to an already-open application first; provide an explicit option to start a new instance. Query product version and API version before enabling product-specific features.
- Prefer database tables and documented API calls for model geometry, load patterns/combinations, materials, analysis status and results. Keep SAFE and ETABS capability maps separate even where API method names are shared.
- First milestone is read-only extraction and validation. Model mutation, analysis runs, and saving are separate approval-gated commands.

## Common exchange contract

Every adapter request/response includes:

```json
{
  "schema_version": "1.0",
  "request_id": "uuid",
  "source_application": "ENGINEER_AI",
  "target_application": "PLAXIS3D",
  "target_version": "2025",
  "operation": "read_model_summary",
  "units": {"length": "m", "force": "kN", "stress": "kPa"},
  "payload": {},
  "dry_run": true
}
```

Responses must include request ID, application/version, units, warnings, errors, source model path/hash, and a timestamp. Reject unknown schema versions, missing units, non-finite values, and unsupported operations.

## Security and reliability

- Bind local services to `127.0.0.1` only; never expose them on a LAN by default.
- Keep passwords in Windows Credential Manager or environment variables; do not store secrets in SQLite, logs, JSON examples, or Git.
- Use allow-listed operations, strict Pydantic schemas, request timeouts, structured logs, and per-operation audit records.
- Default every adapter to read-only/dry-run. Require a confirmation dialog before model edits, analysis execution, or save/overwrite.
- Record exact application build, API version, model hash, unit system, adapter version, and export timestamp.
- Vendor application licenses, API entitlements, installation paths and service ports must be verified on the actual workstation before integration is marked connected.

## Compatibility summary

| Application | Target | Recommended bridge | Current MVP status |
|---|---|---|---|
| Revit | 2027.2 | C# add-in targeting .NET 10 + ExternalEvent + local IPC | Preflight stub; no live bridge yet |
| PLAXIS | 3D 2025 | Remote Scripting + `plxscripting`, isolated worker | Port preflight; no authenticated session yet |
| CSI SAFE | Installed version | CSI OAPI/COM or .NET API | Capability/preflight stub |
| CSI ETABS | Installed version | CSI OAPI/COM or .NET API | Capability/preflight stub |

## Implementation gates

1. **Discovery gate:** confirm installed product build, API assemblies, license/API access, scripting ports and sample model.
2. **Read-only gate:** extract a small known model and compare every key field against the GUI and a manually exported report.
3. **Round-trip gate:** export/import a controlled test model copy and compare geometry, units, loads and identifiers.
4. **Write gate:** enable one narrowly scoped write operation with backup, preview, explicit approval, transaction/rollback, and audit.
5. **Production gate:** regression suite against version-pinned sample models and engineering review sign-off.
