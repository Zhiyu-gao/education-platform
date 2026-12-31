# Engineering and deployment

## Local verification

Run the same blocking source gate used by CI:

```bash
bash scripts/quality_gate.sh
```

Run the API regression suite while the application is running:

```bash
python3 -m pytest -q tests
```

The quality gate uses containers and a clean copy of the source. It does not rely on
host `node_modules`, host Python packages, or an already-built frontend.

## Deployment

Pushing `main` to GitHub (`git push origin main`) triggers the `Deploy to R7000` GitHub Actions workflow. The repository-level self-hosted runner on R7000 invokes `/data/ci/deploy.sh <project>`, which fetches `main` from GitHub, acquires the per-project lock, skips already-deployed commits, and runs `/data/ci/pipeline.sh`.
The pipeline uses a per-project lock and performs these steps in order:

1. Static checks, unit tests where available, and a clean frontend production build.
2. A consistent database backup for word-pk before migrations can run.
3. Docker image builds without replacing running containers.
4. Container startup and HTTP health checks.
5. The complete post-deploy API regression suite.

A quality or image-build failure leaves the current deployment untouched. A startup,
health, or post-deploy test failure checks out the previous Git commit, rebuilds it,
and verifies its health. Databases are never automatically rolled back because doing
so could delete new user data; backups are retained for manual recovery.

Status: `/data/ci/status/edu.status`
Logs: `/data/ci/logs/`
JUnit reports: `/data/ci/reports/`

## Configuration and secrets

Keep secrets only in the server-side `.env` file with mode `600`. Never commit API
keys, JWT signing keys, database passwords, or production cookies. Demo credentials
shown in the UI are intentionally separate from internal signing credentials.
