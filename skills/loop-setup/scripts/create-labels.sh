#!/bin/bash
# Creates the labels of tixloop in a GitHub repository. Existing labels are
# never changed. Without --create, it only lists the labels that are missing.
#
#   create-labels.sh <owner>/<repo> [--create] [--pr-only]
#
# --pr-only: only the labels for pull requests, for tickets on Linear.
set -euo pipefail

repo=${1:?usage: create-labels.sh <owner>/<repo> [--create] [--pr-only]}
shift
create=false
pr_only=false
for arg in "$@"; do
  case "$arg" in
    --create) create=true ;;
    --pr-only) pr_only=true ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

# name|color|description
ticket_labels='queue:grill-me|1D76DB|propose, then wait for a decision
queue:grill-me-auto|1D76DB|propose, then implement right away
queue:codegen|1D76DB|ready to implement
queue:ai-review|1D76DB|ready for AI review
queue:fix|1D76DB|has something to fix
queue:verify|1D76DB|ready to verify
in-progress:grill-me|FBCA04|locked by a grill-me run
in-progress:grill-me-auto|FBCA04|locked by a grill-me-auto run
in-progress:codegen|FBCA04|locked by a codegen run
in-progress:ai-review|FBCA04|locked by an ai-review run
in-progress:fix|FBCA04|locked by a fix run
in-progress:verify|FBCA04|locked by a verify run
needs:human-decision|8250DF|a person decides, then sets queue:codegen
needs:human-review|8250DF|a person reviews and merges, or sets queue:fix
blocked:failed-codegen|D73A4A|the checks could not be made to pass
blocked:needs-human|D73A4A|the fix is stuck
blocked:verify-environment|D73A4A|the environment is broken, not the code
blocked:verify-failed|D73A4A|verification failed three times in a row'
pr_labels='verified|0E8A16|verification passed, with nothing left unverified'

if $pr_only; then labels=$pr_labels; else labels="$ticket_labels
$pr_labels"; fi

existing=$(gh api --paginate "repos/$repo/labels?per_page=100" --jq '.[].name')
missing=0
failed=0
while IFS='|' read -r name color description; do
  if grep -qixF -- "$name" <<<"$existing"; then
    continue
  fi
  missing=$((missing + 1))
  if ! $create; then
    echo "missing: $name"
  elif gh api -X POST "repos/$repo/labels" -f name="$name" -f color="$color" \
    -f description="tixloop: $description" --silent </dev/null; then
    echo "created: $name"
  else
    echo "FAILED: $name" >&2
    failed=$((failed + 1))
  fi
done <<<"$labels"

if [ "$missing" -eq 0 ]; then echo "All labels exist in $repo."; fi
[ "$failed" -eq 0 ]
