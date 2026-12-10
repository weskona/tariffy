#!/usr/bin/env bash
# Wait until the validation (HACS action, hassfest, tests, ruff, release scripts) of a commit has
# passed, so a release is only created after its checks were successful. Exits 1 if one of them
# fails or if they are not done in time.
# Usage: wait-for-validation.sh <commit sha>     (needs GITHUB_REPOSITORY and a token for gh)
# Optional: VALIDATION_TIMEOUT (seconds, default 1800), VALIDATION_INTERVAL (default 20).
set -euo pipefail

sha="${1:?usage: wait-for-validation.sh <commit sha>}"
repo="${GITHUB_REPOSITORY:?GITHUB_REPOSITORY is not set}"
timeout="${VALIDATION_TIMEOUT:-1800}"
interval="${VALIDATION_INTERVAL:-20}"
here="$(cd "$(dirname "$0")" && pwd)"
start=$SECONDS

while :; do
  state="$(gh api --paginate "repos/${repo}/commits/${sha}/check-runs?per_page=100" \
    --jq '.check_runs[] | {name, status, conclusion}' | "${here}/validation-status.sh")"
  case "$state" in
    success)
      echo "Validation of ${sha} passed."
      exit 0
      ;;
    failure)
      echo "::error::The validation of ${sha} failed, no release is created." >&2
      exit 1
      ;;
  esac
  if [ $((SECONDS - start)) -ge "$timeout" ]; then
    echo "::error::The validation of ${sha} was not finished after ${timeout}s, no release is created." >&2
    exit 1
  fi
  echo "Validation of ${sha} is still running, waiting ${interval}s ..."
  sleep "$interval"
done
