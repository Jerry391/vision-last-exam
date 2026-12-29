"""Run the CI detection step up to (but excluding) package installation."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_tasks as vt  # noqa: E402

CI = (ROOT / ".github/workflows/ci.yml").read_text()
DETECT = CI.split("id: detect\n", 1)[1].split("run: |\n", 1)[1]
PREFIX = textwrap.dedent(DETECT.split('          if [ -n "$TARGETS" ]; then', 1)[0])
TASK = "phys-example-001"


class MergeScopeTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
             "-c", "commit.gpgsign=false", *args], cwd=self.repo, text=True
        ).strip()

    def commit(self, *paths):
        for path in paths:
            file = self.repo / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("fixture\n")
        self.git("add", "--", *paths)
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q")
        self.event_base = self.commit(f"tasks/{TASK}/task.toml")

    def checkout_merge(self, *extra):
        self.tip = self.commit(f"tasks/{TASK}/instruction.md", *extra)
        self.git("checkout", "-q", "--detach", self.event_base)
        self.base = self.commit("README.md", "tasks/phys-unrelated-001/task.toml")
        self.git("merge", "-q", "--no-ff", "-m", "test merge", self.tip)

    def detect(self, *, event="pull_request", head="", sha=None, task="", fail=False):
        output = self.repo / "outputs"
        output.write_text("")
        env = dict(os.environ, GITHUB_OUTPUT=str(output), GITHUB_EVENT_NAME=event,
                   GITHUB_SHA=sha or self.git("rev-parse", "HEAD"), PR_HEAD=head)
        script = PREFIX.replace("${{ inputs.task_id }}", task)
        self.assertNotIn("sudo ", script)
        result = subprocess.run(["bash", "-c", script], cwd=self.repo, env=env,
                                capture_output=True, text=True)
        if fail:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(output.read_text(), "")
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return dict(line.split("=", 1) for line in output.read_text().splitlines())

    def scope(self, base):
        with mock.patch.object(vt, "REPO_ROOT", self.repo):
            return vt.validate_pr_diff(base, {TASK: {}}, False, False)[0]

    def test_upstream_files_are_not_pr_changes(self):
        self.checkout_merge()
        self.assertTrue(self.scope(self.event_base))
        values = self.detect(head=self.tip)
        self.assertEqual(values, {"pr_base": self.base, "changed_tasks": TASK, "tests_changed_tasks": ""})
        self.assertEqual(self.scope(values["pr_base"]), [])
        self.assertIn("PR_HEAD: ${{ github.event.pull_request.head.sha }}", CI)
        self.assertIn("PR_BASE: ${{ steps.detect.outputs.pr_base }}", CI)
        self.assertIn('scripts/validate_tasks.py --pr-base "${PR_BASE:?', CI)

    def test_same_base_batch_keeps_both_targets(self):
        self.base = self.event_base
        tip = self.commit(f"tasks/{TASK}/instruction.md", "tasks/phys-other-001/task.toml")
        tree = self.git("rev-parse", "HEAD^{tree}")
        merge = self.git("commit-tree", tree, "-p", self.base, "-p", tip, "-m", "test")
        self.git("checkout", "-q", "--detach", merge)
        self.assertEqual(self.detect(head=tip), {
            "pr_base": self.base, "changed_tasks": f"{TASK} phys-other-001", "tests_changed_tasks": ""
        })

    def test_tests_changed_tasks_tracks_only_tests_subtree(self):
        self.base = self.event_base
        tip = self.commit(f"tasks/{TASK}/tests/evaluate.py", "tasks/phys-other-001/instruction.md")
        tree = self.git("rev-parse", "HEAD^{tree}")
        merge = self.git("commit-tree", tree, "-p", self.base, "-p", tip, "-m", "test")
        self.git("checkout", "-q", "--detach", merge)
        self.assertEqual(self.detect(head=tip), {
            "pr_base": self.base,
            "changed_tasks": f"{TASK} phys-other-001",
            "tests_changed_tasks": TASK,
        })

    def test_real_scope_violations_remain_visible(self):
        self.checkout_merge("other.md", f"tasks/{TASK}/tests/gt.json")
        errors = "\n".join(self.scope(self.detect(head=self.tip)["pr_base"]))
        self.assertIn("other.md", errors)
        self.assertIn("tests/gt.json", errors)
        self.assertNotIn("README.md", errors)

    def test_non_ascii_paths_stay_inside_their_task(self):
        note = f"tasks/{TASK}/authoring/提示.md"
        self.base = self.event_base
        for paths in ((note,), (note, f"tasks/{TASK}/instruction.md")):
            with self.subTest(paths=paths):
                self.git("checkout", "-q", "--detach", self.base)
                tip = self.commit(*paths)
                tree = self.git("rev-parse", "HEAD^{tree}")
                merge = self.git("commit-tree", tree, "-p", self.base, "-p", tip, "-m", "test")
                self.git("checkout", "-q", "--detach", merge)
                self.assertEqual(self.detect(head=tip), {"pr_base": self.base, "changed_tasks": TASK, "tests_changed_tasks": ""})
                self.assertEqual(self.scope(self.base), [])

    def test_mismatched_checkout_or_missing_parent_fails_closed(self):
        self.detect(head=self.event_base, fail=True)
        self.checkout_merge()
        self.detect(head=self.tip, sha=self.event_base, fail=True)
        self.detect(head=self.base, fail=True)
        self.detect(head="", fail=True)
        tree = self.git("rev-parse", "HEAD^{tree}")
        multi = self.git("commit-tree", tree, "-p", self.base, "-p", self.tip,
                         "-p", self.event_base, "-m", "unexpected third parent")
        self.git("checkout", "-q", "--detach", multi)
        self.detect(head=self.tip, fail=True)
        self.git("checkout", "-q", "--detach", self.tip)
        self.detect(head=self.tip, fail=True)

    def test_non_pr_events_do_not_need_merge_parents(self):
        self.assertEqual(self.detect(event="push"), {"changed_tasks": "", "tests_changed_tasks": ""})
        self.assertEqual(self.detect(event="workflow_dispatch"), {"changed_tasks": "", "tests_changed_tasks": ""})
        self.assertEqual(self.detect(event="workflow_dispatch", task=TASK),
                         {"changed_tasks": TASK, "tests_changed_tasks": TASK})

    def test_harbor_robustness_step_wires_frozen_flags_and_skip_code(self):
        self.assertIn("scripts/check_verifier_robustness.py", CI)
        self.assertIn("--strict-duplicate-keys", CI)
        self.assertIn("--no-strict-duplicate-keys", CI)
        self.assertIn("--strict-duplicate-keys --strict-extreme-values", CI)
        self.assertIn("--no-strict-duplicate-keys --no-strict-extreme-values", CI)
        self.assertIn('elif [ "$ROB_RC" -eq 3 ]; then', CI)
        self.assertIn('-v "$PWD/tasks/$tid/task.toml:/task.toml:ro"', CI)


if __name__ == "__main__":
    unittest.main()
