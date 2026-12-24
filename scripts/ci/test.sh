#!/usr/bin/env bash
# Run the education-platform automated test suite (permissions + business flows + AI service).
set -euo pipefail
cd "$(dirname "$0")/../.."
export EDU_BASE_URL="${EDU_BASE_URL:-http://127.0.0.1:81}"
exec /usr/bin/python3 -m pytest -q tests "$@"