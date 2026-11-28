#!/usr/bin/env bash
# Create (or reuse) the two backup issues used during the live demo.
#   A: freshly submitted finding, waits for the triage workflow comment.
#   B: same finding, already triaged, with a decision record comment.

set -euo pipefail

repository="${1:-}"

if [[ ! "$repository" =~ ^[A-Za-z0-9-]+/[A-Za-z0-9_.-]+$ ]]; then
	echo 'Usage: create-backup-issues.sh OWNER/REPOSITORY' >&2
	exit 1
fi

for dependency in gh jq; do
	command -v "$dependency" >/dev/null || { echo "Missing dependency: $dependency" >&2; exit 1; }
done
gh repo view "$repository" --json nameWithOwner >/dev/null

title='[Bug Bash] Second Pay possible while first payment result is unknown'

finding_body() {
	local marker="$1"

	cat <<EOF
<!-- demo-backup:${marker} -->
### Finding type

Risk or fragile condition

### Charter or perspective

Recovery - interrupted checkout

### What did you observe?

After an interrupted submission, the user can return to checkout and select Pay again while the first payment result is unknown.

### Why is this interesting or risky?

The user may create a duplicate payment or receive contradictory recovery messages.

### Evidence and reproducibility

Environment: payment sandbox, sandbox account
Steps: add items to cart, select Pay, interrupt the network immediately, return to checkout
Observed result: Pay is enabled again while the first payment is still pending
Evidence attached: none (teaching scenario)

### Potential impact if confirmed

High - critical journey, safety, security, legal, privacy, or material financial impact

### Context

Mobile browser, payment sandbox, existing cart, interrupted network after Pay.

### Before submitting

- [X] I captured an observation and evidence rather than only a conclusion.
- [X] I did not include secrets, personal data, or real customer data.
EOF
}

find_issue() {
	local marker="$1"
	gh api --paginate "repos/$repository/issues?state=all&labels=bug-bash&per_page=100" |
		jq -cs --arg marker "<!-- demo-backup:$marker -->" '
			[.[][] | select(.pull_request == null and ((.body // "") | contains($marker))) |
			{number, state}]'
}

ensure_issue() {
	local marker="$1"
	local matches number state url
	matches="$(find_issue "$marker")" || return 1
	if [[ "$(jq length <<< "$matches")" -gt 1 ]]; then
		echo "Multiple backup issues for $marker; resolve duplicates manually." >&2
		return 1
	fi
	number="$(jq -r '.[0].number // empty' <<< "$matches")"
	state="$(jq -r '.[0].state // empty' <<< "$matches")"
	if [[ -n "$number" ]]; then
		if [[ "$state" == closed ]]; then
			gh issue reopen "$number" --repo "$repository" >/dev/null || return 1
		fi
		echo "Reusing issue $marker: #$number" >&2
	else
		url="$(finding_body "$marker" | gh issue create --repo "$repository" \
			--title "$title" --body-file - --label bug-bash --label needs-triage)" || return 1
		if [[ ! "$url" =~ /issues/([0-9]+)$ ]]; then
			echo "Unexpected issue URL: $url" >&2
			return 1
		fi
		number="${BASH_REMATCH[1]}"
		echo "Created issue $marker: #$number" >&2
	fi
	echo "$number"
}

get_comments() {
	gh api --paginate "repos/$repository/issues/$1/comments?per_page=100" | jq -cs 'add // []'
}

wait_for_triage_comment() {
	local number="$1" attempt comments
	for ((attempt = 1; attempt <= 24; attempt++)); do
		comments="$(get_comments "$number")" || return 2
		if jq -e 'any(.[]; .user.login == "github-actions[bot]" and ((.body // "") | startswith("## Bug Bash triage")))' <<< "$comments" >/dev/null; then
			return 0
		fi
		if ((attempt < 24)); then sleep 5; fi
	done
	return 1
}

require_triage() {
	if wait_for_triage_comment "$1"; then
		echo "Triage comment present on #$1." >&2
	else
		echo "Could not verify triage comment on #$1. Inspect Actions and API access." >&2
		return 1
	fi
}

issue_a="$(ensure_issue A)"
require_triage "$issue_a"
issue_b="$(ensure_issue B)"
require_triage "$issue_b"

gh issue edit "$issue_b" --repo "$repository" \
	--add-label 'finding:risk' --add-label 'decision-needed' --remove-label 'needs-triage' >/dev/null

comments="$(get_comments "$issue_b")"
if ! jq -e 'any(.[]; ((.body // "") | startswith("## Quality Decision Record")) and ((.body // "") | contains("Teaching example only.")))' <<< "$comments" >/dev/null; then
	gh issue comment "$issue_b" --repo "$repository" --body-file - >/dev/null <<'EOF'
## Quality Decision Record

> Teaching example only. It is not a production approval.

| Field | Decision |
| --- | --- |
| Context | Release of the revised checkout recovery flow. |
| Risk | Duplicate payment or contradictory recovery state after an interrupted Pay. |
| Evidence | Reproduced once in a sandbox after interrupting connectivity; backend idempotency is still unconfirmed. |
| Alternatives | Ship as is and monitor (rejected: impact too high); disable retry entirely (rejected: blocks legitimate recovery). |
| Decision | Hold release of the changed recovery UI until payment state is made explicit and duplicate-submit behaviour is verified. |
| Durable outcome | Design (explicit pending state) · Test (integration test for duplicate submit) · Telemetry (payment-state events) |
| Authority | Checkout Product Manager |
| Owner | Checkout Engineering Lead |
| Residual risk | The provider's delayed webhook behaviour has not been tested under all regional conditions. |
| Review date | Before the next release candidate. |
EOF
	echo "Decision record added to #${issue_b}." >&2
fi

echo "ISSUE_A=https://github.com/${repository}/issues/${issue_a}"
echo "ISSUE_B=https://github.com/${repository}/issues/${issue_b}"
echo "TRIAGE_COMMENT_OK=true"
