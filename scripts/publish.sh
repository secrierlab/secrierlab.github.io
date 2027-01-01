#!/usr/bin/env bash
# Used by the workflows: commit the given paths and ask GitHub Pages to rebuild.
set -euo pipefail
message="$1"; shift

git add -A -- "$@"
if git diff --cached --quiet; then
  echo "Nothing changed."
  exit 0
fi
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git commit -m "$message"
git pull --rebase origin "$GITHUB_REF_NAME"
git push origin "HEAD:$GITHUB_REF_NAME"

# Commits made by a workflow do not start a Pages build on their own.
gh api -X POST "repos/$GITHUB_REPOSITORY/pages/builds" \
  || echo "::warning::Saved, but the website was not rebuilt. It will be at the next edit."
