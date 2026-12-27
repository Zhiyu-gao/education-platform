#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NODE_IMAGE="docker.m.daocloud.io/library/node:20"
PYTHON_IMAGE="python:3.13-slim"
MAVEN_IMAGE="docker.m.daocloud.io/library/maven:3-eclipse-temurin-8"
mkdir -p /data/ci/m2

echo "[quality] Java unit tests"
docker run --rm -v "$ROOT/backend:/src:ro" -v /data/ci/m2:/root/.m2 \
  "$MAVEN_IMAGE" sh -c '
    mkdir -p /workspace && cp -a /src/. /workspace/ &&
    cp /src/settings.xml /root/.m2/settings.xml && cd /workspace &&
    mvn -B -pl zhiyu -am test
  '

echo "[quality] AI service lint and syntax"
docker run --rm -v "$ROOT/ai_service:/ai_service:ro" \
  -v edu-pip-cache:/root/.cache/pip "$PYTHON_IMAGE" sh -c '
    pip install -q ruff==0.15.9 -i https://pypi.tuna.tsinghua.edu.cn/simple &&
    ruff check --config /ai_service/.ruff.toml /ai_service &&
    python -c "import ast,pathlib; files=list(pathlib.Path(\"/ai_service\").rglob(\"*.py\")); [ast.parse(p.read_text(), filename=str(p)) for p in files]; print(f\"Python syntax: {len(files)} files OK\")"
  '

echo "[quality] Business frontend lint and full production build"
docker run --rm -v "$ROOT/frontend:/src:ro" \
  -v edu-npm-cache:/root/.npm "$NODE_IMAGE" sh -c '
    mkdir -p /quality && cp -a /src/. /quality/ && cd /quality &&
    npm ci --registry=https://registry.npmmirror.com --no-audit --no-fund &&
    npm run lint && npm run build:prod
  '
echo "[quality] edu PASS"
