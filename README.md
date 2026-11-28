# Bug Bash Demo

[![Quality checks](https://github.com/ludovicobesana/bug-bash-demo/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/ludovicobesana/bug-bash-demo/actions/workflows/quality.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Releases](https://img.shields.io/github/v/release/ludovicobesana/bug-bash-demo)](https://github.com/ludovicobesana/bug-bash-demo/releases)

A practical, decision-focused Bug Bash workflow using GitHub Issues, issue forms and GitHub Actions.

**Start with the [Bug Bash Playbook by Ludovico Besana](https://www.ludovicobesana.com/resources/bug-bash-playbook).** It is the companion resource for this repository.

This repository demonstrates the process, not a checkout implementation. The payment scenario, findings and decisions are teaching examples, not verified production incidents.

## Why this project exists

A Bug Bash should reduce uncertainty and improve a decision, not maximise bug count. Capture observations, investigate risk, and turn material findings into durable protections.

```mermaid
flowchart LR
    A[Production signals] --> B[Risk map]
    B --> C[Charter]
    C --> D[Finding]
    D --> E[Human triage]
    E --> F[Decision and durable protection]
    F --> B
```

GitHub provides a shared record. Automation supports the process without deciding severity, assigning responsibility, closing findings or accepting risk.

## Explore the demo

| Step | Resource |
| --- | --- |
| Understand the release decision and risks | [Risk map](docs/RISK-MAP.md) |
| Pick an exploratory mission | [Charter library](docs/CHARTER-LIBRARY.md) |
| Capture a finding | [Issue form](https://github.com/ludovicobesana/bug-bash-demo/issues/new?template=bug-bash-finding.yml) |
| See an untriaged teaching example | [Backup A / issue #1](https://github.com/ludovicobesana/bug-bash-demo/issues/1) |
| See a triaged teaching example | [Backup B / issue #2](https://github.com/ludovicobesana/bug-bash-demo/issues/2) |
| Record a material decision | [Quality Decision Record](docs/DECISION-RECORD.md) |
| Turn the checkout risk into engineering work | [Recovery acceptance contract](docs/CHECKOUT-RECOVERY.md) |

Issues #1 and #2 intentionally represent the same observation at different stages. Do not interpret them as two independent product defects. Please do not close or edit these teaching fixtures during rehearsal.

## Run your own Bug Bash

### Prerequisites

- Git, Bash, GitHub CLI (`gh`) and `jq` installed.
- A GitHub account authenticated with `gh auth login` and write access to the target repository.
- GitHub Issues and GitHub Actions enabled.
- Permission to push workflows (the `workflow` scope for a classic personal access token, or equivalent permissions).

### Setup

Create a fork or copy this repository into a new GitHub repository, then clone your copy. Avoid running the demo against the upstream repository or a production issue tracker.

```bash
git clone https://github.com/OWNER/REPOSITORY.git
cd REPOSITORY
gh auth status
bash scripts/bootstrap-labels.sh OWNER/REPOSITORY
```

Replace `OWNER/REPOSITORY` with your actual target. The bootstrap script creates or updates the demo labels, including their colours and descriptions. The Issue Form only applies labels that already exist.

Ensure `.github/workflows/triage-bug-bash-finding.yml` is on the target's default branch. Open **Issues → New issue → Bug Bash finding**, submit the values from [the demo scenario](docs/DEMO-SCENARIO.md), then check the issue for the automated triage comment.

### Prepare a live demonstration

Optionally seed two backup findings in your own demo repository:

```bash
bash .claude/skills/setup-bug-bash-demo/scripts/create-backup-issues.sh OWNER/REPOSITORY
```

The script creates or reuses A (fresh finding) and B (triaged finding with a teaching decision record). Run setup sequentially, not from multiple terminals. Verify both links, labels and comments before a workshop. The [Claude Code setup skill](.claude/skills/setup-bug-bash-demo/SKILL.md) describes the same preparation workflow.

## Five-minute workshop

| Time | Action | Learning objective |
| --- | --- | --- |
| 0:00 | Show the risk map | Start from uncertainty, not generic testing. |
| 0:45 | Pick a charter | Guide exploration without prescribing every step. |
| 1:30 | Open the finding form | A finding is not automatically a defect. |
| 2:30 | Submit the checkout recovery scenario | Capture evidence before diagnosis. |
| 3:15 | Show the triage comment | Automation preserves the question; humans own the decision. |
| 4:00 | Review the decision record | Agree on durable protection, owner and review date. |
| 4:45 | Revisit the risk map | Feed new knowledge into the next session. |

Use the backup issues if Actions is slow. Do not use real payment details, credentials or customer data.

## Finding lifecycle

| Stage | Labels / action |
| --- | --- |
| Capture | `bug-bash`, `needs-triage` |
| Investigate | Choose a `finding:*` label based on evidence |
| Decide | Use `decision-needed` when a material decision remains |
| Protect | Link implementation, tests, telemetry, design, requirements or documentation |
| Review | Record owner, residual risk and review date; use `accepted-risk` only after human approval |

Remove `needs-triage` only once triage is complete. A finding may be closed after evidence disproves it or the agreed follow-up is recorded; closure alone is not evidence of protection.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Missing automatic labels | Run the label bootstrap against the correct repository before submitting. |
| No triage comment | Confirm Actions is enabled, the workflow is on the default branch, and the issue has `bug-bash`. Inspect `gh run list --repo OWNER/REPOSITORY`. |
| HTTP 403 | Check repository permissions, token scopes and organization Actions policies. |
| Backup script reports missing comments | Inspect the workflow run and the issue comments before presenting. |
| Checkout cannot be launched | Expected: there is no frontend, backend, payment provider or sandbox in this repository. Use a fictional scenario or a separate test system. |

## Repository structure

```text
.github/ISSUE_TEMPLATE/    Finding form and chooser
.github/workflows/         GitHub Actions automation
.claude/skills/            Optional workshop setup skill
docs/                      Risks, charters, decisions and acceptance contract
scripts/                   Label bootstrap and triage automation
tests/                     Deterministic regression tests
```

## Quality checks

Run these commands locally from the repository root (requires Python 3, Bash, jq, ShellCheck and actionlint):

```bash
git ls-files -z '*.sh' | xargs -0 -n 1 bash -n
git ls-files -z '*.sh' | xargs -0 shellcheck
actionlint
python3 -m unittest discover -s tests -v
```

The regression tests use an isolated fake GitHub CLI, not a real repository or credentials. They cover repeated setup, pagination, duplicate markers, closed fixtures, missing triage comments and API read failures. The GitHub Actions quality workflow runs on pull requests and pushes to main. A real issue-event smoke test is documented in [issue #5](https://github.com/ludovicobesana/bug-bash-demo/issues/5). Repeat the full setup in a disposable repository before a workshop; mocked tests do not prove GitHub permissions or form rendering.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md). Report infrastructure defects separately from teaching scenarios, include reproducible evidence, and keep changes narrowly scoped.

## References and further reading

- [Bug Bash Playbook](https://www.ludovicobesana.com/resources/bug-bash-playbook)
- [GitHub Issue Form syntax](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms)
- [GitHub Actions events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [GitHub Actions permissions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [Managing labels](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/managing-labels)
- [Aaron Spencer's projects](https://www.aaronspencer.com/projects)

## License

Released under the [MIT License](LICENSE). See [CHANGELOG.md](CHANGELOG.md) for version history and [SECURITY.md](SECURITY.md) for vulnerability reporting. Maintainers: see [release and repository settings](docs/MAINTENANCE.md).
