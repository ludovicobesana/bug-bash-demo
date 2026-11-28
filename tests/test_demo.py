"""Exercise the real shell scripts with an isolated fake GitHub CLI."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BACKUP = ".claude/skills/setup-bug-bash-demo/scripts/create-backup-issues.sh"
REPO = "example/demo"
TRIAGE = {"user": {"login": "github-actions[bot]"}, "body": "## Bug Bash triage\nExample"}
FAKE_GH = r'''#!/usr/bin/env python3
import json, os, sys
from pathlib import Path

path = Path(os.environ["FAKE_GH_STATE"])
state = json.loads(path.read_text())
args = sys.argv[1:]
def save():
    path.write_text(json.dumps(state))
def emit(value):
    print(json.dumps(value))
def pages(items):
    # Simulate multiple API pages even with a small test fixture.
    if items:
        for item in items:
            emit([item])
    else:
        emit([])

if args[:2] == ["repo", "view"]:
    emit({"nameWithOwner": "example/demo"})
elif args[:2] == ["label", "create"]:
    state["labels"][args[2]] = args[args.index("--color") + 1]
    save()
elif args[:2] == ["api", "--paginate"]:
    endpoint = args[2]
    if state.get("read_error"):
        sys.exit(1)
    if "/comments?" in endpoint:
        number = endpoint.split("/")[-2]
        pages(state["comments"].get(number, []))
    elif "/issues?" in endpoint:
        pages(state["issues"])
    else:
        sys.exit(2)
elif args[:3] == ["api", "--method", "POST"]:
    number = args[3].split("/")[-2]
    body = args[args.index("--raw-field") + 1].removeprefix("body=")
    state["comments"].setdefault(number, []).append(
        {"user": {"login": "github-actions[bot]"}, "body": body}
    )
    save()
    emit({})
elif args[:2] == ["issue", "create"]:
    number = max([issue["number"] for issue in state["issues"]] + [0]) + 1
    state["issues"].append({"number": number, "state": "open", "body": sys.stdin.read()})
    state["comments"][str(number)] = [] if state.get("missing_triage") else [
        {"user": {"login": "github-actions[bot]"}, "body": "## Bug Bash triage\nExample"}
    ]
    save()
    print(f"https://github.com/example/demo/issues/{number}")
elif args[:2] == ["issue", "reopen"]:
    next(issue for issue in state["issues"] if issue["number"] == int(args[2]))["state"] = "open"
    save()
elif args[:2] == ["issue", "edit"]:
    state["edits"].append(args[2:])
    save()
elif args[:2] == ["issue", "comment"]:
    state["comments"].setdefault(args[2], []).append(
        {"user": {"login": "maintainer"}, "body": sys.stdin.read()}
    )
    save()
else:
    print(f"Unexpected gh call: {args}", file=sys.stderr)
    sys.exit(2)
'''


class DemoScripts(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        directory = Path(self.temp.name)
        self.state = directory / "state.json"
        self.write({"issues": [], "comments": {}, "labels": {}, "edits": []})
        for name, content in (("gh", FAKE_GH), ("sleep", "#!/bin/sh\nexit 0\n")):
            executable = directory / name
            executable.write_text(content)
            executable.chmod(0o755)
        self.env = dict(os.environ, PATH=f"{directory}:{os.environ['PATH']}",
                        FAKE_GH_STATE=str(self.state))

    def read(self):
        return json.loads(self.state.read_text())

    def write(self, state):
        self.state.write_text(json.dumps(state))

    def run_script(self, path, *args, success=True):
        result = subprocess.run(["bash", str(ROOT / path), *args], env=self.env,
                                capture_output=True, text=True, timeout=30)
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def test_bootstrap_is_repeatable(self):
        self.run_script("scripts/bootstrap-labels.sh", REPO)
        self.run_script("scripts/bootstrap-labels.sh", REPO)
        labels = self.read()["labels"]
        self.assertEqual(len(labels), 11)
        self.assertIn("bug-bash", labels)
        self.assertIn("needs-triage", labels)

    def test_invalid_repository_rejected(self):
        self.run_script("scripts/bootstrap-labels.sh", "invalid", success=False)
        self.run_script(BACKUP, "invalid", success=False)
        self.run_script("scripts/post-triage.sh", REPO, "invalid", success=False)
        self.assertEqual(self.read()["labels"], {})

    def test_triage_post_is_idempotent(self):
        self.run_script("scripts/post-triage.sh", REPO, "1")
        self.run_script("scripts/post-triage.sh", REPO, "1")
        self.assertEqual(len(self.read()["comments"]["1"]), 1)

    def test_triage_finds_existing_bot_comment_on_later_page(self):
        state = self.read()
        state["comments"]["1"] = [{"user": {"login": "human"}, "body": "Hello"}, TRIAGE]
        self.write(state)
        self.run_script("scripts/post-triage.sh", REPO, "1")
        self.assertEqual(len(self.read()["comments"]["1"]), 2)

    def test_human_comment_does_not_suppress_triage(self):
        state = self.read()
        state["comments"]["1"] = [{"user": {"login": "human"}, "body": "## Bug Bash triage"}]
        self.write(state)
        self.run_script("scripts/post-triage.sh", REPO, "1")
        self.assertEqual(len(self.read()["comments"]["1"]), 2)

    def test_failed_read_does_not_create_comments(self):
        state = self.read()
        state["read_error"] = True
        self.write(state)
        self.run_script("scripts/post-triage.sh", REPO, "1", success=False)
        self.run_script(BACKUP, REPO, success=False)
        self.assertEqual(self.read()["comments"], {})
        self.assertEqual(self.read()["issues"], [])

    def test_backup_setup_reuses_issues_and_reopens_closed_fixture(self):
        first = self.run_script(BACKUP, REPO)
        self.assertIn("TRIAGE_COMMENT_OK=true", first.stdout)
        state = self.read()
        self.assertEqual(len(state["issues"]), 2)
        self.assertEqual(len(state["comments"]["2"]), 2)
        self.assertIn("--remove-label", state["edits"][0])
        state["issues"][0]["state"] = "closed"
        self.write(state)
        second = self.run_script(BACKUP, REPO)
        self.assertIn("ISSUE_A=https://github.com/example/demo/issues/1", second.stdout)
        state = self.read()
        self.assertEqual(len(state["issues"]), 2)
        self.assertEqual(state["issues"][0]["state"], "open")
        self.assertEqual(len(state["comments"]["2"]), 2)

    def test_missing_triage_fails_setup_without_creating_b(self):
        state = self.read()
        state["missing_triage"] = True
        self.write(state)
        self.run_script(BACKUP, REPO, success=False)
        self.assertEqual(len(self.read()["issues"]), 1)

    def test_duplicate_marker_fails_without_mutation(self):
        state = self.read()
        state["issues"] = [{"number": n, "state": "open", "body": "<!-- demo-backup:A -->"}
                           for n in (1, 2)]
        self.write(state)
        self.run_script(BACKUP, REPO, success=False)
        self.assertEqual(self.read(), state)

    def test_missing_triage_on_b_fails_without_decision(self):
        state = self.read()
        state["issues"] = [{"number": n, "state": "open", "body": f"<!-- demo-backup:{m} -->"}
                           for n, m in ((1, "A"), (2, "B"))]
        state["comments"] = {"1": [TRIAGE], "2": []}
        self.write(state)
        self.run_script(BACKUP, REPO, success=False)
        self.assertEqual(self.read()["edits"], [])
        self.assertEqual(self.read()["comments"]["2"], [])


if __name__ == "__main__":
    unittest.main()
