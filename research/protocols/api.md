# Local HTTP API v1

Base URL http://127.0.0.1:8000. The same process serves docs/ and JSON endpoints. No authentication, external model calls, job persistence or production deployment is provided.

| Method | Path | Contract |
|---|---|---|
| GET | /api/v1/health | status and schema version |
| GET | /api/v1/catalog | profiles, policies and allowed parameter ranges |
| POST | /api/v1/simulate | validated configuration -> summary, trace, realized scenario |

Example:
```sh
curl -s http://127.0.0.1:8000/api/v1/simulate \
  -H 'Content-Type: application/json' \
  -d '{"profile":"compound","policy":"mean_service","weeks":20,"seed":400,"horizon":5,"samples":5}'
```

Profiles: normal, delay, outage, compound. Supported policies: fixed, demand_match, v03_selected, reserve16, mean, mean_service, cvar, cvar_service, worst. central_mpc12 remains a CLI baseline and is deliberately excluded from this bounded API. Weeks 14–30; seed 0–999999; horizon 2–8; samples 2–8. Unknown fields, booleans as numbers and unsupported policies fail validation. Request body <=8192 bytes; two concurrent computations; 400 invalid request, 413 size, 415 content type, 503 busy, 500 internal failure. Socket timeout is not a hard CPU execution deadline.

Response: schema_version, config, summary, trace (one row per node-week), scenario (realized path, returned after simulation). No API keys required. The browser can export this full JSON. Static Pages cannot run these endpoints; use local serve script.
