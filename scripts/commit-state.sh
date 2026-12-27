#!/usr/bin/env bash
# Commit pipeline state back to the repo, retrying on concurrent pushes.
set -u
git config user.name "A.S. bot"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add state data 2>/dev/null
git diff --cached --quiet && { echo "No state changes"; exit 0; }
# Cloudflare Pages skips "[skip ci]" commits; let it rebuild the site only when an episode
# goes public or gets its YouTube Short (no GitHub workflow runs on push either way).
skip=" [skip ci]"
git diff --cached -U0 -- state/episodes | grep -qE '^\+ *"(status": "published|url": "https://youtube\.com/shorts/)' && skip=""
git commit -q -m "state: $1$skip"
guard_and_amend() {
  kept=$(python3 scripts/guard_state.py) || return 1
  [ -z "$kept" ] && return 0
  echo "$kept"
  git commit -q --amend --no-edit --allow-empty
}
for i in 1 2 3 4 5; do
  # -X theirs lets this job's copy win; guard_state.py keeps origin's copy of any episode posted meanwhile
  if git pull -q --rebase -X theirs origin main && guard_and_amend && git push -q origin HEAD:main; then
    # tells poll.yml to run the website build check (site.yml) for commits that rebuild the site
    [ -z "$skip" ] && [ -n "${GITHUB_OUTPUT:-}" ] && echo "site=true" >> "$GITHUB_OUTPUT"
    exit 0
  fi
  sleep $((i * 3))
done
echo "Failed to push state" && exit 1
