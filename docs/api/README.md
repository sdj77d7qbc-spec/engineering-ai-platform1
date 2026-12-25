# API

Interactive docs at `/docs` (Swagger) and `/redoc` when the backend is running.

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness probe |
| GET/POST | `/api/projects` | List / create projects |
| GET | `/api/projects/{id}` | Fetch one project (404 if missing) |
| DELETE | `/api/projects/{id}` | Delete a project (204; 404 if missing) |
| POST | `/api/structural/concrete/beam-flexure` | ACI 318 beam flexure check |
| POST | `/api/structural/steel/tension-member` | AISC 360 tensile yielding check |
| POST | `/api/geotechnical/soil/bearing-capacity` | Terzaghi bearing capacity |
| POST | `/api/geotechnical/retaining-wall/stability` | Overturning + sliding stability |

The frontend **Engineering** page (`/engineering`) posts to these endpoints and
renders the results. Set `NEXT_PUBLIC_API_URL` so the browser can reach the backend
(default `http://localhost:8000`).

### Example

```bash
curl -X POST http://localhost:8000/api/structural/concrete/beam-flexure \
  -H 'Content-Type: application/json' \
  -d '{"b":300,"d":450,"fc":30,"fy":420,"as_provided":1200,"mu":150}'
# -> {"phi_mn_kn_m":189.18,"a_mm":65.88,"adequate":true}
```
