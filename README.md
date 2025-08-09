# Penguin API

FastAPI service for penguin species classification. Deployed to Google Cloud Run and runnable locally with Docker.

## Live Service

- **Cloud Run URL:** [https://penguin-api-114574810436.us-central1.run.app/](https://penguin-api-114574810436.us-central1.run.app/)

## Demo Video

Please find the demo video below:

demo.mp4


## Quick Start (Local, with Docker)

```powershell
# 1) Build
docker build -t penguin-api .

# 2) Run with local model
$MODEL = "C:\Users\framz\OneDrive\Documents\GitHub\Assignment2_KhadijaRamzi\app\data\model.json"
docker run --rm -p 8080:8080 `
  --mount type=bind,source="$MODEL",target=/models/model.json,readonly `
  -e MODEL_PATH=/models/model.json `
  penguin-api

# Open docs
start http://localhost:8080/docs
```

## Cloud Run Deploy (Artifact Registry)

```bash
# Build & push (Artifact Registry)
gcloud builds submit --tag us-central1-docker.pkg.dev/aidi2004-a2-khadijaramzi/penguin-repo/penguin-api:latest

# Deploy
gcloud run deploy penguin-api \
  --image=us-central1-docker.pkg.dev/aidi2004-a2-khadijaramzi/penguin-repo/penguin-api:latest \
  --platform=managed \
  --region=us-central1 \
  --allow-unauthenticated \
  --port=8080 \
  --set-env-vars=MODEL_PATH=/models/model.json
```

## Environment Variables

- `MODEL_PATH` — absolute path to the model inside the container (used in dev and prod when baked into the image).
- *(Optional, alternative source)* `GCS_BUCKET_NAME`, `GCS_BLOB_NAME` — if loading model from GCS. Cloud Run SA needs **Storage Object Viewer**.

## Endpoints

- `GET /health` — readiness probe. Returns `{ "status": "ready" | "not_ready" }`.
- `GET /docs` — Swagger UI.
- `POST /predict` — returns classification. **Request/response** depend on your features; example below.

### Example Request (PowerShell)

```powershell
$body = @{ feature1 = 1.2; feature2 = 3.4; feature3 = 5.6 } | ConvertTo-Json
curl.exe http://localhost:8080/predict -Method POST -ContentType "application/json" -Body $body
```

## Development Notes

- Prefer local model via `MODEL_PATH` during development for fast startup.
- When using GCS, ensure `GCS_BLOB_NAME` is the **exact** object key (e.g., `app/data/model.json`).
- For Windows PowerShell, use backticks for line continuation and `curl.exe` to avoid alias issues.

## Troubleshooting

- **Port in use**: `docker ps` then `docker stop <container>` or map a different host port `-p 8090:8080`.
- **Health says not\_ready**: Check logs, confirm model path/mount, or verify GCS object exists and permissions.
- **Docker Desktop errors**: Start Docker Desktop, switch to Linux engine, `wsl --shutdown`.

---

## Production Considerations (FAQ)

### What edge cases might break your model in production that aren't in your training data?

- Out-of-distribution inputs (unseen measurement ranges, missing fields, NaNs).
- Sensor/units mismatch (cm vs mm), locale number formats (comma decimal separators).
- Adversarial or malformed requests (strings where floats expected, empty JSON, huge payloads).
- Data drift: seasonal or habitat changes shifting feature distributions.
- Class imbalance in live traffic (e.g., one species dominating) affecting thresholds.

**Mitigations:** strict request validation (Pydantic), schema/version headers, default/NaN handling, input range checks, drift monitoring, and reject/flag OOD inputs.

### What happens if your model file becomes corrupted?

- Loader throws JSON/deserialize error → service should fail readiness and keep returning `not_ready` (503 on `/predict`).

**Mitigations:** checksum on startup, versioned artifacts, fallback to last-known-good model, blue/green rollout with health checks, alert on load failure.

### What's a realistic load for a penguin classification service?

- CPU-only FastAPI JSON model typically handles **100–500 RPS** per instance depending on model size and instance vCPU.
- With small JSON/tree models, expect higher; with deep models, lower.

**Action:** run a baseline with k6/Locust (e.g., 50 → 200 RPS ramp) and record p50/p95 latency.

### How would you optimize if response times are too slow?

- Profile hotspots; move heavy init to startup.
- Use `uvicorn --workers N` (CPU-bound) or async I/O for network-bound work.
- Preload model; cache encodings; avoid per-request filesystem I/O.
- Use faster instance class or add autoscaling min instances.
- Consider model simplification, quantization, or run on a small GPU if justified.

### What metrics matter most for ML inference APIs?

- **Availability** (uptime, error rate), **Latency** (p50/p95/p99), **Throughput** (RPS), **Resource** (CPU/RAM), **Model** (accuracy/precision/recall, drift), **Business** (conversion, cost per 1k requests).

### Why is Docker layer caching important for build speed? (Did you leverage it?)

- Caches unchanged layers (e.g., dependency installs) → dramatically faster rebuilds.
- Yes: Dockerfile copies dependency files first, runs `pip install`, then copies source to maximize cache hits.

### What security risks exist with running containers as root?

- Privilege escalation if container escape occurs; broader file system access; riskier mounted volumes.

**Mitigations:** run as non-root user, read-only FS, drop capabilities, minimal base image, pin dependencies, secrets via env/Workload Identity (avoid baking keys).

### How does cloud auto-scaling affect your load test results?

- Cold starts/scale-out can spike latency during ramps; steady-state improves once instances warm.

**Mitigations:** set min instances for predictable latency; use warm-up phases in tests; analyze warm vs. steady metrics.

### What would happen with 10x more traffic?

- If autoscaling enabled: more instances spin up → higher cost; potential quota limits.
- If disabled or capped: increased queueing → higher latency/timeouts.

**Plan:** enforce rate limits, set autoscaling limits, load test to quota, add caching/CDN if applicable.

### How would you monitor performance in production?

- Cloud Run metrics: request count, latency, CPU/memory.
- App logs with structured logging; error tracking (Sentry/Cloud Error Reporting).
- Custom metrics: prediction confidence, OOD rate, input ranges.

### How would you implement blue-green deployment?

- Deploy new revision (green) alongside current (blue); run health checks and smoke tests; shift traffic gradually (Cloud Run traffic splitting); roll back instantly if issues.

### What would you do if deployment fails in production?

- Keep previous healthy revision; roll back traffic to it; investigate logs/build; fix and redeploy. Use CI/CD to gate promotions on smoke tests.

### What happens if your container uses too much memory?

- Cloud Run may throttle/kill container (OOM). Requests will error or retry elsewhere.

**Mitigations:** set appropriate memory limits, monitor memory, avoid loading unnecessary assets, stream large data, choose instance size that fits the model.

---

## License

Educational purposes only

