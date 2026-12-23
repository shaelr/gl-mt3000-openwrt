#!/usr/bin/env bash
# FETCH_HEAD is the original MT3000 main branch fetched by the workflow.
set -euo pipefail
upstream=$(git rev-parse --verify 'FETCH_HEAD^{commit}')
if git merge-base --is-ancestor "$upstream" HEAD; then
    echo "MT3000 history is current."
    exit 0
fi

# A failed publish can be resumed only while main still points at its build.
if ! git show-ref --verify --quiet "refs/tags/$(cat SOURCE)"; then
    echo "Waiting for the current firmware release tag before syncing history."
    exit 0
fi

# Never import wrapper files or let their version pins skip a firmware build.
before=$(git rev-parse 'HEAD^{tree}')
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git merge --no-ff -s ours -m "Merge upstream MT3000 history through ${upstream:0:12} and retain fork files" "$upstream"
test "$(git rev-parse 'HEAD^{tree}')" = "$before"
git push origin HEAD:refs/heads/main
