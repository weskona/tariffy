#!/usr/bin/env bash
# Tests for validation-status.sh. Run: .github/scripts/test-validation-status.sh
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
script="${here}/validation-status.sh"
fail=0
check() { if [ "$2" = ok ]; then echo "ok   - $1"; else echo "FAIL - $1"; fail=1; fi; }

# run <description> <expected> <json lines>
run() {
  local out
  out="$(printf '%s\n' "$3" | "$script" 2>&1)"
  [ "$out" = "$2" ] && check "$1" ok || { echo "   got: $out"; check "$1" bad; }
}

ok_runs='{"name":"Validate HACS","status":"completed","conclusion":"success"}
{"name":"Hassfest","status":"completed","conclusion":"success"}
{"name":"Tests","status":"completed","conclusion":"success"}
{"name":"Ruff","status":"completed","conclusion":"success"}
{"name":"Test release scripts","status":"completed","conclusion":"success"}'

run "all checks passed"                       success "$ok_runs"
run "other checks are ignored"                success "${ok_runs}
{\"name\":\"Create Release\",\"status\":\"in_progress\",\"conclusion\":null}
{\"name\":\"Sync docs/wiki to the wiki\",\"status\":\"completed\",\"conclusion\":\"failure\"}"
run "a running check is pending"              pending "${ok_runs/\"Tests\",\"status\":\"completed\",\"conclusion\":\"success\"/\"Tests\",\"status\":\"in_progress\",\"conclusion\":null}"
run "a missing check is pending"              pending "$(printf '%s\n' "$ok_runs" | grep -v Hassfest)"
run "no checks yet is pending"                pending ""
run "a failed check is a failure"             failure "${ok_runs/\"Ruff\",\"status\":\"completed\",\"conclusion\":\"success\"/\"Ruff\",\"status\":\"completed\",\"conclusion\":\"failure\"}"
run "a cancelled check is a failure"          failure "${ok_runs/\"Ruff\",\"status\":\"completed\",\"conclusion\":\"success\"/\"Ruff\",\"status\":\"completed\",\"conclusion\":\"cancelled\"}"
run "a failure wins over a pending check"     failure "$(printf '%s\n' "${ok_runs/\"Ruff\",\"status\":\"completed\",\"conclusion\":\"success\"/\"Ruff\",\"status\":\"completed\",\"conclusion\":\"failure\"}" | grep -v Hassfest)"

# every name the release waits for must be a job of validate.yml, or the release would wait in vain
workflow="${here}/../workflows/validate.yml"
for name in "Validate HACS" "Hassfest" "Tests" "Ruff" "Test release scripts"; do
  grep -q "name: ${name}\$" "$workflow" && check "validate.yml has the job '${name}'" ok || check "validate.yml has the job '${name}'" bad
done

exit $fail
