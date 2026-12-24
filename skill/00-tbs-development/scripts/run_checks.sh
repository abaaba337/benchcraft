#!/usr/bin/env bash
# Run every upstream static check on one task package, on a temporary copy laid out as upstream expects.
# Usage: run_checks.sh <task-dir>
# Exit status: 0 if all checks pass, 1 if any fails, 2 if the checks cannot be run.
set -euo pipefail

[ $# -eq 1 ] && [ -f "$1/task.toml" ] || { echo "usage: $0 <task-dir with a task.toml>" >&2; exit 2; }

TASK="$(cd "$1" && pwd)"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
CHECKS="$REPO/dependency/upstream/ci_checks"
[ -d "$CHECKS" ] || { echo "upstream rules missing: run dependency/fetch_upstream.sh" >&2; exit 2; }

# check-task-path needs the folder tasks/<domain>/<field>/<name>, in lower case and with hyphens
field() {
  python3 -c 'import sys, tomllib
value = tomllib.load(open(sys.argv[1], "rb")).get("metadata", {}).get(sys.argv[2])
print("-".join((value or "missing").lower().split()))' "$TASK/task.toml" "$1"
}
DEST="tasks/$(field domain)/$(field field)/$(basename "$TASK")"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/$(dirname "$DEST")"
cp -r "$TASK" "$WORK/$DEST"
cd "$WORK"

# check-task-path reads the list of valid fields from .github/ in the current folder
ln -s "$REPO/dependency/upstream/.github" .github
unset GITHUB_WORKSPACE

failed=0
for check in "$CHECKS"/check-*.sh; do
  name="$(basename "$check" .sh)"
  if output="$(bash "$check" "$DEST" 2>&1)"; then
    echo "PASS $name"
  else
    echo "FAIL $name"
    printf '%s\n' "$output" | sed 's/^/     /'
    failed=$((failed + 1))
  fi
done

echo
echo "$failed static check(s) failed"
echo "Not run here: similarity, proposal link, verifier output. The review sandbox covers similarity and verifier output."
[ "$failed" -eq 0 ]
