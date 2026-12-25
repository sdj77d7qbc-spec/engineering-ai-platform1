# API

Interactive docs at `/docs` (Swagger) and `/redoc` when the backend is running.

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness probe |
| GET/POST | `/api/projects` | List / create projects |
| GET | `/api/projects/{id}` | Fetch one project (404 if missing) |
| DELETE | `/api/projects/{id}` | Delete a project (204; 404 if missing) |
| POST | `/api/structural/concrete/beam-flexure` | RC beam flexural design — sizes required As (ACI 318 **or** EC2) |
| POST | `/api/structural/steel/tension-member` | Tension yielding + net-section rupture (AISC 360 **or** EC3) |
| POST | `/api/structural/retaining-wall/rc-design` | RC design of a cantilever wall's stem, toe & heel — flexure + one-way shear (ACI 318 **or** EC2) |
| POST | `/api/geotechnical/soil/bearing-capacity` | Terzaghi strip-footing bearing capacity |
| POST | `/api/geotechnical/retaining-wall/stability` | Cantilever wall external stability — Rankine active pressure → overturning, sliding, bearing/eccentricity (with surcharge + optional water table) |

These calculations are ported from the `desktop/` engineering core: dual-code where
noted, and each response includes an `assumptions`/limitations list. The bearing-capacity
endpoint uses the **Terzaghi** convention (Nc = 5.7 at φ'=0, Nγ = 1.5·(Nq−1)·tan φ').

The frontend **Engineering** page (`/engineering`) posts to these endpoints and
renders the results. Set `NEXT_PUBLIC_API_URL` so the browser can reach the backend
(default `http://localhost:8000`).

### Example

```bash
curl -X POST http://localhost:8000/api/structural/concrete/beam-flexure \
  -H 'Content-Type: application/json' \
  -d '{"b":300,"d":500,"fc":30,"fy":500,"mu":120,"standard":"ACI318"}'
# -> {"standard":"ACI 318 simplified flexure","required_as_mm2":553.35,
#     "provided_as_mm2":553.35,"design_moment_knm":120.0,"utilization":1.0,
#     "status":"PASS","assumptions":[...]}
```
