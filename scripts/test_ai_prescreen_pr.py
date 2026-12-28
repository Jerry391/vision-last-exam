#!/usr/bin/env python3
"""Offline unit tests for scripts/ai_prescreen_pr.py apply/anti-loop helpers."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import ai_prescreen_pr as ap  # noqa: E402


class AiPrescreenTests(unittest.TestCase):
    def test_render_bounce_comment_contains_markers_and_fixes(self):
        bundle = {"number": 42, "author": "alice", "head_sha": "a" * 40}
        verdict = {
            "recommendation": "BOUNCE_FOR_FIX",
            "provisional_tier": "Needs Fix",
            "closest_v01_task": "phys-pour-volume-001",
            "actionable_fixes": [
                {
                    "rule": "TASK_DESIGN.md §2.2",
                    "location": "PR description",
                    "evidence": "Missing airgapped xhigh failure log.",
                }
            ],
            "advisory_notes": [{"rule": "Originality", "note": "Check overlap with pour-volume."}],
            "human_eye_checks": ["Inspect frame 0 and final frame for leaks."],
        }
        body, is_bounce = ap.render_prescreen_comment(bundle, verdict)
        self.assertTrue(is_bounce)
        self.assertIn(ap.PRESCREEN_MARKER, body)
        self.assertIn(f"{ap.BOUNCE_MARKER_PREFIX}{'a' * 40} -->", body)
        self.assertIn("TASK_DESIGN.md §2.2", body)
        self.assertIn("at most once per PR", body)
        self.assertIn("Inspect frame 0 and final frame for leaks.", body)

    def test_render_pass_comment_has_no_bounce_marker(self):
        bundle = {"number": 42, "author": "alice", "head_sha": "b" * 40}
        verdict = {
            "recommendation": "PASS_TO_HUMAN",
            "provisional_tier": "Strong Accept",
            "actionable_fixes": [],
            "advisory_notes": [],
            "human_eye_checks": ["Verify native audio sync."],
        }
        body, is_bounce = ap.render_prescreen_comment(bundle, verdict)
        self.assertFalse(is_bounce)
        self.assertIn(ap.PRESCREEN_MARKER, body)
        self.assertNotIn(ap.BOUNCE_MARKER_PREFIX, body)
        self.assertIn("Verify native audio sync.", body)

    def test_check_apply_eligibility_enforces_anti_loop_and_scope(self):
        good_body = (
            "- **Solvability Reason:** Frames 10–15 clearly show the reference marker and uniquely determine the 3D angle within 0.5 deg.\n"
            "- **Frontier Model Failure:** GPT-6.3 Astra xhigh airgapped run scored reward = 0 (misread phase inversion).\n"
        )
        base_pr = {
            "number": 42,
            "state": "open",
            "draft": False,
            "user": {"login": "alice"},
            "labels": [{"name": "new-task"}],
            "requested_reviewers": [],
            "body": good_body,
            "head": {"sha": "a" * 40, "ref": "task", "repo": {"full_name": "fork/vle"}},
        }
        files = [{"filename": "tasks/phys-brand-new-001/task.toml"}]
        ci_runs = {
            "workflow_runs": [
                {
                    "id": 1,
                    "created_at": "2026-12-28T00:00:00Z",
                    "event": "pull_request",
                    "path": ".github/workflows/ci.yml",
                    "head_sha": "a" * 40,
                    "head_repository": {"full_name": "fork/vle"},
                    "head_branch": "task",
                    "pull_requests": [{"number": 42}],
                    "status": "completed",
                    "conclusion": "success",
                }
            ]
        }

        def fake_api(endpoint, env, paginate=False, method="GET", payload=None):
            if endpoint.endswith("/pulls/42"):
                return pr_obj
            if endpoint.endswith("/files?per_page=100"):
                return files
            if endpoint.endswith("/reviews?per_page=100"):
                return reviews_obj
            if endpoint.endswith("/comments?per_page=100"):
                return comments_obj
            if "/actions/workflows/ci.yml/runs?" in endpoint:
                return ci_runs_obj
            raise AssertionError(endpoint)

        with patch.object(ap, "gh_api_json", side_effect=fake_api), patch.object(
            ap, "load_frozen_v01_ids", return_value={"phys-frozen-001"}
        ):
            # Clean new-task PR with complete body -> eligible
            pr_obj, reviews_obj, comments_obj, ci_runs_obj = dict(base_pr), [], [], dict(ci_runs)
            ok, _ = ap.check_apply_eligibility("o/r", 42, {})
            self.assertTrue(ok)

            # Blank/untouched PR template -> blocked at $0 before LLM call
            pr_obj = dict(base_pr, body="## Summary\n<!-- placeholder -->\n- **Solvability Reason:**\n")
            ok, reason = ap.check_apply_eligibility("o/r", 42, {})
            self.assertFalse(ok)
            self.assertIn("zero-API gate", reason)

            # require_green_ci blocks when CI is not green, allows when green
            pr_obj = dict(base_pr)
            ci_runs_obj = {"workflow_runs": []}
            ok, reason = ap.check_apply_eligibility("o/r", 42, {}, require_green_ci=True)
            self.assertFalse(ok)
            self.assertIn("CI is not green", reason)

            ci_runs_obj = dict(ci_runs)
            ok, _ = ap.check_apply_eligibility("o/r", 42, {}, require_green_ci=True)
            self.assertTrue(ok)

            # Already pre-screened once -> ineligible (anti-loop)
            comments_obj = [{"body": f"{ap.PRESCREEN_MARKER}\nPrior run."}]
            ok, reason = ap.check_apply_eligibility("o/r", 42, {})
            self.assertFalse(ok)
            self.assertIn("anti-loop", reason)

            # Force overrides anti-loop and body gate
            ok, _ = ap.check_apply_eligibility("o/r", 42, {}, force=True)
            self.assertTrue(ok)

            # skip-ai-prescreen label -> ineligible
            comments_obj = []
            pr_obj = dict(base_pr, labels=[{"name": "new-task"}, {"name": ap.SKIP_LABEL}])
            ok, _ = ap.check_apply_eligibility("o/r", 42, {})
            self.assertFalse(ok)

            # Frozen v0.1 task-fix -> ineligible
            pr_obj = dict(base_pr)
            files = [{"filename": "tasks/phys-frozen-001/tests/evaluate.py"}]
            ok, _ = ap.check_apply_eligibility("o/r", 42, {})
            self.assertFalse(ok)

    def test_render_comment_supports_canonical_rubric_schema(self):
        bundle = {"number": 99, "author": "bob", "head_sha": "c" * 40}
        verdict = {
            "recommendation": "BOUNCE_FOR_FIX",
            "provisional_tier": "Needs Fix",
            "one_line_summary": "Missing xhigh failure run and tolerance mismatch.",
            "actionable_fixes": [
                {
                    "code": "prompt_verifier_mismatch_or_edge_bug",
                    "rule_ref": "TASK_DESIGN.md §4.3",
                    "location": "tasks/art-test-001/tests/evaluate.py:42",
                    "issue": "Instruction requires 1e-3 deg but verifier accepts 0.02 deg",
                    "how_to_fix": "Align evaluate.py tolerance with instruction.md",
                }
            ],
            "advisory_notes": [
                "Closest v0.1 task is art-lightfield-001; bottleneck differs.",
                "Verify physical glare cues in frame 4.",
            ],
            "human_eye_checks": ["Check final frame for uncropped answer overlay."],
        }
        body, is_bounce = ap.render_prescreen_comment(bundle, verdict)
        self.assertTrue(is_bounce)
        self.assertIn("**TASK_DESIGN.md §4.3** (`tasks/art-test-001/tests/evaluate.py:42`)", body)
        self.assertIn("Instruction requires 1e-3 deg", body)
        self.assertIn("Align evaluate.py tolerance with instruction.md.", body)
        self.assertIn("Closest v0.1 task is art-lightfield-001", body)
        self.assertIn("Missing xhigh failure run and tolerance mismatch.", body)

    def test_blind_probe_degrades_gracefully_on_model_error_or_skip(self):
        bundle = {"task_id": "phys-demo-001", "file_texts": {"tasks/phys-demo-001/instruction.md": "Predict JSON."}}
        self.assertIn("skipped", ap.run_blind_probe(bundle, "k", "https://example.invalid/v1", "skip", {}))
        with patch.object(ap, "call_openai_chat", side_effect=RuntimeError("model not found")):
            out = ap.run_blind_probe(bundle, "k", "https://example.invalid/v1", "gpt-4o-mini", {})
            self.assertIn("skipped due to model error", out)

    def test_contact_sheets_of_same_named_videos_do_not_overwrite(self):
        videos = ("clip.mp4", "clip.mov", "left/clip.mp4", "right/clip.mp4")
        names = {ap.pm.sheet_name("phys-demo-001", Path(v)) for v in videos}
        self.assertEqual(len(names), len(videos))
        self.assertTrue(all("/" not in n and n.startswith("phys-demo-001__") for n in names), names)

    def test_select_ai_tier_label_guards_reject_strictly(self):
        fix = [{"code": "shortcut_or_high_random_baseline", "rule_ref": "§4.1", "issue": "x", "how_to_fix": "y"}]
        self.assertEqual(ap.select_ai_tier_label({"provisional_tier": "Strong Accept", "confidence": "high", "actionable_fixes": []}), "ai:strong-accept")
        self.assertEqual(ap.select_ai_tier_label({"provisional_tier": "Strong Accept", "confidence": "high", "actionable_fixes": fix}), "ai:needs-fix")
        self.assertEqual(ap.select_ai_tier_label({"provisional_tier": "Borderline", "confidence": "medium", "actionable_fixes": []}), "ai:borderline")
        # Reject requires BOTH confidence=high AND concrete actionable_fixes
        self.assertEqual(ap.select_ai_tier_label({"provisional_tier": "Reject", "confidence": "medium", "actionable_fixes": fix}), "ai:needs-fix")
        self.assertEqual(ap.select_ai_tier_label({"provisional_tier": "Reject", "confidence": "high", "actionable_fixes": []}), "ai:borderline")
        self.assertEqual(ap.select_ai_tier_label({"provisional_tier": "Reject", "confidence": "high", "actionable_fixes": fix}), "ai:reject")

    def test_auto_close_only_triggers_for_high_confidence_substantive_reject(self):
        substantive = [{"code": "shortcut_or_high_random_baseline", "rule_ref": "§4.1", "issue": "Blind text scores 1.0", "how_to_fix": "Remove shortcut"}]
        minor_only = [{"code": "clear_taxonomy_misclassification", "rule_ref": "§1.2", "issue": "Wrong capability", "how_to_fix": "Fix label"}]
        self.assertTrue(ap.should_auto_close_reject({"provisional_tier": "Reject", "confidence": "high", "actionable_fixes": substantive}))
        self.assertFalse(ap.should_auto_close_reject({"provisional_tier": "Reject", "confidence": "high", "actionable_fixes": minor_only}))
        self.assertFalse(ap.should_auto_close_reject({"provisional_tier": "Reject", "confidence": "medium", "actionable_fixes": substantive}))
        self.assertFalse(ap.should_auto_close_reject({"provisional_tier": "Needs Fix", "confidence": "high", "actionable_fixes": substantive}))

        bundle = {"number": 77, "author": "carol", "head_sha": "d" * 40, "labels": ["new-task"]}
        verdict = {"recommendation": "BOUNCE_FOR_FIX", "provisional_tier": "Reject", "confidence": "high", "actionable_fixes": substantive}
        body, is_bounce = ap.render_prescreen_comment(bundle, verdict)
        self.assertTrue(is_bounce)
        self.assertIn("closing this PR for now", body)
        self.assertIn("reopen the PR right away", body)

        calls = []
        def fake_api(endpoint, env, paginate=False, method="GET", payload=None):
            calls.append((method, endpoint, payload))
            return {}
        with patch.object(ap, "gh_api_json", side_effect=fake_api):
            ap.apply_prescreen_result("o/r", bundle, verdict, {}, dry_run=False)
        self.assertTrue(any(m == "PATCH" and ep.endswith("/pulls/77") and p == {"state": "closed"} for m, ep, p in calls))


if __name__ == "__main__":
    unittest.main()
