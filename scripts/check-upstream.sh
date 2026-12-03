#!/usr/bin/env bash
# Report which vendored skills have upstream changes since their pinned commit.
#
# A vendored skill is any skills/<name>/ folder with an UPSTREAM.md. From that
# file this reads the first github.com/<owner>/<repo> link and the first
# 40-character commit hash, and assumes the skill lives at skills/<name>/ in
# the upstream repo (true for every vendored skill so far).
#
# Prints a Markdown report on stdout. Exit 0 = all up to date, 10 = at least
# one skill has upstream changes, anything else = the check itself failed.
# Needs: gh (authenticated; GH_TOKEN in CI).
set -euo pipefail

cd "$(dirname "$0")/.."
outdated=0
report=""

for upstream in skills/*/UPSTREAM.md; do
  name=$(basename "$(dirname "$upstream")")
  repo=$(grep -oE 'github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+' "$upstream" | head -1 | sed 's#github.com/##; s#\.git$##')
  pinned=$(grep -oE '\b[0-9a-f]{40}\b' "$upstream" | head -1)
  if [[ -z "$repo" || -z "$pinned" ]]; then
    echo "error: could not read repo or commit from $upstream" >&2
    exit 2
  fi

  branch=$(gh api "repos/$repo" --jq .default_branch)
  changed=$(gh api "repos/$repo/compare/$pinned...$branch" \
    --jq "[.files[]?.filename | select(startswith(\"skills/$name/\"))] | .[]")
  head_sha=$(gh api "repos/$repo/commits/$branch" --jq .sha)

  if [[ -n "$changed" ]]; then
    outdated=1
    count=$(printf '%s\n' "$changed" | wc -l | tr -d ' ')
    report+="### \`$name\` — $count file(s) changed upstream"$'\n\n'
    report+="Pinned \`${pinned:0:7}\`, upstream \`$branch\` is at \`${head_sha:0:7}\`. "
    report+="[Compare](https://github.com/$repo/compare/$pinned...$branch)"$'\n\n'
    while IFS= read -r f; do report+="- \`$f\`"$'\n'; done <<< "$changed"
    report+=$'\n'
  else
    report+="- \`$name\` is up to date with $repo (pinned \`${pinned:0:7}\`)"$'\n'
  fi
done

printf '%s' "$report"
if [[ $outdated -eq 1 ]]; then
  printf '\nTo update a skill, follow the steps in its `UPSTREAM.md`.\n'
  exit 10
fi
