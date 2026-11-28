#!/usr/bin/env bash
# Post one triage prompt per issue, including on workflow reruns.
set -euo pipefail

repository="${1:-}"
issue="${2:-}"
if [[ ! "$repository" =~ ^[A-Za-z0-9-]+/[A-Za-z0-9_.-]+$ || ! "$issue" =~ ^[1-9][0-9]*$ ]]; then
	echo 'Usage: post-triage.sh OWNER/REPOSITORY ISSUE_NUMBER' >&2
	exit 1
fi

# Read all pages. A failed API read must never be treated as "no comment".
comments="$(gh api --paginate "repos/$repository/issues/$issue/comments?per_page=100" | jq -cs 'add // []')"
if jq -e 'any(.[]; .user.login == "github-actions[bot]" and ((.body // "") | startswith("## Bug Bash triage")))' <<< "$comments" >/dev/null; then
	echo "Triage prompt already present on #$issue."
	exit 0
fi

body="$(cat <<'EOF'
## Bug Bash triage

This issue is a finding, not yet a verdict. During triage:

1. Confirm or reject the observation with the available evidence.
2. Identify the risk, affected journey, and missing oracle or requirement.
3. Decide the durable outcome: code, test, design, telemetry, monitoring, requirement, documentation, or accepted risk.
4. Name the owner and review date for any material decision.

Do not optimise this review for bug count. Optimise it for a clearer decision and stronger protection.
EOF
)"

gh api --method POST "repos/$repository/issues/$issue/comments" --raw-field "body=$body" >/dev/null
