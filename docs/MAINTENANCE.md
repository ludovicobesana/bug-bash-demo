# Maintenance and releases

## Repository settings

A repository administrator should protect the default branch via Settings > Branches (or a ruleset).

- Require a pull request before merging.
- Require the status check `test` from the Demo quality checks workflow and require branches to be up to date before merging.
- Disable force pushes and deletion of the protected branch.
- Do not require a separate approving reviewer for a solo-maintainer repository unless another reviewer is available.
- Enable private vulnerability reporting under Settings > Security if supported.

The following optional GitHub CLI command applies classic branch protection to this demo. It replaces the existing classic protection configuration: inspect existing protection first and do not use this blindly if custom rules already exist. It requires repository administration permission.

```bash
gh api --method PUT repos/ludovicobesana/bug-bash-demo/branches/main/protection \
  --input - <<'JSON'
{
  "required_status_checks": {"strict": true, "contexts": ["test"]},
  "enforce_admins": true,
  "required_pull_request_reviews": {"required_approving_review_count": 0},
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false
}
JSON
```

Confirm the check's exact displayed name in the repository settings before applying. Verify protection after changing it.

## Release process

1. Update VERSION (semantic version without the v prefix) and CHANGELOG.md in a PR.
2. Review the change, pass all quality checks, and merge to main.
3. The release job publishes the version only after the push quality checks pass, only in the upstream repository. Existing releases are not overwritten. Existing unpublished tags require manual investigation.
4. Verify the resulting tag, release notes and linked workflow run.

For a workshop, use a release tag for a stable starting point. For live integration, use a disposable repository with Actions and Issues enabled and test opening a labeled finding, applying the label later, repeated labeling, and repeated backup setup. Confirm exactly one bot triage comment per issue and close only the synthetic smoke-test issues.
