#!/usr/bin/env bash
set -euo pipefail

# Instar release helper — safe, interactive template
# Usage: ./scripts/instar_release.sh [--dry-run]

DRY_RUN=1
if [[ "${1:-}" == "--no-dry-run" ]]; then
  DRY_RUN=0
fi

echo "Instar release helper — dry run: ${DRY_RUN}"

# 1) Ensure on main branch
BRANCH=$(git rev-parse --abbrev-ref HEAD)
if [[ "$BRANCH" != "main" ]]; then
  echo "You are on $BRANCH. Switch to 'main' before releasing. Aborting." >&2
  exit 1
fi

# 2) Pull latest
echo "Pulling latest from origin/main..."
git pull --ff-only

# 3) Run tests
echo "Running tests (pytest)..."
if ! pytest -q; then
  echo "Tests failed. Fix issues before release." >&2
  exit 2
fi

# 4) Confirm merge branch
read -r -p "Name of Instar branch to merge (e.g., instar/v2): " INST_BRANCH
if [[ -z "$INST_BRANCH" ]]; then
  echo "No branch provided; aborting." >&2
  exit 1
fi

read -r -p "Proceed to merge $INST_BRANCH into main? (y/N): " CONF
if [[ "$CONF" != "y" && "$CONF" != "Y" ]]; then
  echo "Aborted by user.";
  exit 0;
fi

# 5) Merge and tag
if [[ $DRY_RUN -eq 1 ]]; then
  echo "DRY RUN: git merge --no-ff $INST_BRANCH -m 'Merge $INST_BRANCH — molting complete'"
  echo "DRY RUN: pytest"
  echo "DRY RUN: git tag -a ${INST_BRANCH} -m 'Instar release ${INST_BRANCH}'"
  echo "DRY RUN: git push origin main --follow-tags"
  echo "DRY RUN: echo \"INFO [${INST_BRANCH}]: Molted into new architecture\" >> RITUAL.log"
else
  git merge --no-ff "$INST_BRANCH" -m "Merge $INST_BRANCH — molting complete"
  pytest
  git tag -a "$INST_BRANCH" -m "Instar release $INST_BRANCH"
  git push origin main --follow-tags
  echo "INFO [${INST_BRANCH}]: Molted into new architecture" >> RITUAL.log
fi

echo "Done. Remember: always keep rituals human-led and reversible."