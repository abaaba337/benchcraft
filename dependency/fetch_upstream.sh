#!/usr/bin/env bash
# Fetch the pinned Terminal-Bench-Science rules (guides, rubrics, checks, tools) into dependency/upstream/.
# Task packages are left out; pass --with-tasks to fetch them as well.
set -euo pipefail

REPO=https://github.com/harbor-framework/terminal-bench-science.git
COMMIT=fc419feb6495613b40b4b8c7049ab93ca58087e0

case "${1:-}" in
  "")           DIRS=(rubrics ci_checks tools .github) ;;
  --with-tasks) DIRS=(rubrics ci_checks tools .github tasks lite) ;;
  *)            echo "usage: $0 [--with-tasks]" >&2; exit 2 ;;
esac

DEST="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/upstream"

# Large task data stays on the server
export GIT_LFS_SKIP_SMUDGE=1

if [ ! -d "$DEST/.git" ]; then
  git clone --quiet --filter=blob:none --no-checkout "$REPO" "$DEST"
fi

git -C "$DEST" sparse-checkout set --cone "${DIRS[@]}"
git -C "$DEST" cat-file -e "$COMMIT^{commit}" 2>/dev/null || git -C "$DEST" fetch --quiet origin "$COMMIT"
git -C "$DEST" checkout --quiet --detach "$COMMIT"
echo "Terminal-Bench-Science rules at $(git -C "$DEST" rev-parse --short HEAD) in $DEST"
