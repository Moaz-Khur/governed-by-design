#!/usr/bin/env bash
# One-time setup for the exercises and labs. Safe to re-run.
set -euo pipefail

echo "==> OPA (policy labs)"
if ! command -v opa >/dev/null; then
  curl -fsSL -o /tmp/opa https://openpolicyagent.org/downloads/latest/opa_linux_amd64_static
  sudo install -m 0755 /tmp/opa /usr/local/bin/opa && rm /tmp/opa
fi

echo "==> Python companion services"
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r code/implementation/python/requirements-dev.txt
python -m pip install --quiet pyyaml

cat <<'MSG'

Ready. Try:
  cd code/implementation/python && pytest -q              # the companion services' tests
  cd code/implementation && opa test policies config/jurisdictions/uk.yaml -v
  cd code/implementation/java && ./gradlew test             # the Java platform
  cd web && npm ci && npm run build:content && npm run dev  # the web reader on port 3000

Exercises are in exercises/ (see exercises/README.md).
MSG
