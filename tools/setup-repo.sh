#!/usr/bin/env bash
# One-time setup after "Use this template": creates the deployment branches and protects them.
#
#   - creates `development` and `qa` from `main` (a template copies only the default branch);
#   - creates or updates the ruleset `protected-branches` on main, qa and development:
#     pull requests only, required checks `validate` and `branch-policy`, no force-push, no deletion.
#
# Requires the GitHub CLI (`gh`) signed in with admin rights on the repository. Safe to run more than once.
#
# Usage:
#   tools/setup-repo.sh [--repo owner/name] [--approvals N] [--dry-run]
#
# Docs: https://docs.sommatic.ai/en/git-sync/ci/
set -euo pipefail

REPO=""
APPROVALS=0
DRY_RUN=0
RULESET_NAME="protected-branches"
BRANCHES=(development qa)

while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo) REPO="$2"; shift 2 ;;
    --approvals) APPROVALS="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) sed -n '2,14p' "$0"; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

if ! command -v gh >/dev/null 2>&1; then
  echo "The GitHub CLI (gh) is required: https://cli.github.com" >&2
  exit 1
fi

if [[ ! "$APPROVALS" =~ ^[0-9]+$ ]]; then
  echo "--approvals must be a number" >&2
  exit 2
fi

if [[ -z "$REPO" ]]; then
  REPO="$(gh repo view --json nameWithOwner --jq .nameWithOwner)"
fi

run() {
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] gh $*"
    return 0
  fi
  gh "$@" >/dev/null
}

echo "Repository: $REPO"

MAIN_SHA="$(gh api "repos/$REPO/git/ref/heads/main" --jq .object.sha)"

for branch in "${BRANCHES[@]}"; do
  if gh api "repos/$REPO/git/ref/heads/$branch" >/dev/null 2>&1; then
    echo "Branch $branch already exists"
    continue
  fi
  echo "Creating branch $branch from main ($MAIN_SHA)"
  run api "repos/$REPO/git/refs" -f "ref=refs/heads/$branch" -f "sha=$MAIN_SHA"
done

RULESET="$(cat <<JSON
{
  "name": "$RULESET_NAME",
  "target": "branch",
  "enforcement": "active",
  "conditions": {
    "ref_name": {
      "include": ["refs/heads/main", "refs/heads/qa", "refs/heads/development"],
      "exclude": []
    }
  },
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": $APPROVALS,
        "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": false,
        "require_last_push_approval": false,
        "required_review_thread_resolution": false
      }
    },
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": false,
        "required_status_checks": [{ "context": "validate" }, { "context": "branch-policy" }]
      }
    }
  ],
  "bypass_actors": []
}
JSON
)"

RULESET_ID="$(gh api "repos/$REPO/rulesets" --jq ".[] | select(.name == \"$RULESET_NAME\") | .id" 2>/dev/null || true)"

if [[ -n "$RULESET_ID" ]]; then
  echo "Updating ruleset $RULESET_NAME ($RULESET_ID), required approvals: $APPROVALS"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] gh api --method PUT repos/$REPO/rulesets/$RULESET_ID --input -"
    echo "$RULESET"
  else
    echo "$RULESET" | gh api --method PUT "repos/$REPO/rulesets/$RULESET_ID" --input - >/dev/null
  fi
else
  echo "Creating ruleset $RULESET_NAME, required approvals: $APPROVALS"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] gh api --method POST repos/$REPO/rulesets --input -"
    echo "$RULESET"
  else
    echo "$RULESET" | gh api --method POST "repos/$REPO/rulesets" --input - >/dev/null
  fi
fi

echo "Done. Next: replace the placeholder ids in environments/*.json (see docs/getting-started.md)."
