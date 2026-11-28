# Contributing

This is a teaching repository for [the Bug Bash Playbook](https://www.ludovicobesana.com/resources/bug-bash-playbook), not an application under test.

## Report a problem

Use the [finding form](https://github.com/ludovicobesana/bug-bash-demo/issues/new?template=bug-bash-finding.yml) for workshop observations or infrastructure defects. Clearly identify which you are reporting, the environment, reproduction steps, expected and actual behaviour, and redacted evidence. Never include real customer data, payment data or secrets.

Issues #1 and #2 are permanent examples of different triage stages. Leave them intact for live demonstrations.

## Submit changes

Fork the repository, create a focused branch and open a pull request. Explain the risk, the change, how you validated it and any remaining limitations. Link the relevant issue; use closing keywords only for actual resolved repository defects, not teaching fixtures.

For changes to scripts and workflows, run the [quality checks](README.md#quality-checks) and exercise setup in a disposable repository you control. Confirm labels, triage comments, repeated setup, and failure handling. Do not test against the upstream issue tracker.

For documentation changes, verify relative links and ensure fictional evidence is clearly identified. Avoid claims of payment correctness without a real implementation and reproducible evidence.

Contributions are licensed under the repository's [MIT License](LICENSE). Report security issues through [SECURITY.md](SECURITY.md), not public issues.
