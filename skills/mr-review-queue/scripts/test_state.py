"""Unit tests for mr-review-queue state.py."""

import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import state


def make_evidence(lanes_override=None):
    lanes = {
        "dm_and_mpim": {
            "complete": True,
            "pages_exhausted": True,
            "queries": [{"search_query": "to:me", "filter_date_on": "2026-12-10"}],
            "hits": 0,
            "validation": "checked",
        },
        "mentions": {
            "complete": True,
            "pages_exhausted": True,
            "queries": [
                {"search_query": "<@U0A3Q93B1SM>", "filter_date_on": "2026-12-10"}
            ],
            "hits": 0,
            "validation": "checked",
        },
        "participated_threads": {
            "complete": True,
            "pages_exhausted": True,
            "queries": [
                {
                    "filter_threads_only": True,
                    "filter_users_with": "U0A3Q93B1SM",
                    "filter_date_on": "2026-12-10",
                }
            ],
            "hits": 0,
            "validation": "checked",
        },
        "review_channels": {
            "complete": True,
            "pages_exhausted": True,
            "queries": [{"channel": "C0CCC4VV9J4"}],
            "hits": 0,
            "validation": "checked",
        },
        "unreads_canary": {
            "complete": True,
            "pages_exhausted": True,
            "queries": [{"channel_types": "dm"}, {"channel_types": "group_dm"}],
            "omissions_recovered": 0,
            "validation": "checked",
        },
        "gitlab_reviewer_assignments": {
            "complete": True,
            "pages_exhausted": True,
            "queries": [{"reviewer_username": "k15n", "state": "opened"}],
            "hits": 0,
            "validation": "checked",
        },
    }
    if lanes_override:
        lanes.update(lanes_override)
    return {
        "lanes": lanes,
        "pending_reviewed": True,
        "reviews_completed": [],
        "new_drafts": [],
        "blockers": [],
    }


class StateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmp.name) / "state.sqlite3")
        self.runs_dir = Path(self.tmp.name) / "runs"
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self.reviews_dir = Path(self.tmp.name) / "code-reviews"
        self.reviews_dir.mkdir(parents=True, exist_ok=True)
        self.db = state.connect(self.db_path)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def test_mr_dedup_and_head_sha_change(self):
        t0 = datetime(2026, 12, 10, 18, 0, tzinfo=timezone.utc)
        started = state.start(self.db, "mr-review-queue", now=t0)
        self.assertEqual(started["status"], "started")
        token = started["token"]

        # Lease contention
        busy = state.start(self.db, "mr-review-queue", now=t0 + timedelta(minutes=1))
        self.assertEqual(busy["status"], "busy")

        # Unreviewed MR
        chk1 = state.check_mr(
            self.db,
            "butlerinc/butler",
            1234,
            "sha_v1",
            reviews_dir=str(self.reviews_dir),
        )
        self.assertFalse(chk1["already_reviewed"])
        self.assertFalse(chk1["head_changed"])

        # Record MR review and linked Slack ask
        state.record_mr(
            self.db,
            token,
            "butlerinc/butler",
            1234,
            "sha_v1",
            verdict="Approve with nits",
            report_path="/Users/kaushik/Code/.claude/code-reviews/MR-1234-review.md",
            summary="Clean change with one minor naming nit.",
            now=t0,
        )
        state.record_ask(
            self.db,
            token,
            "C0CCC4VV9J4",
            "1700000000.000100",
            "drafted",
            link="https://slack.com/archives/C0CCC4VV9J4/p1700000000000100",
            reason="MR !1234 reviewed at sha_v1; draft attached.",
            project="butlerinc/butler",
            mr_iid=1234,
            head_sha="sha_v1",
            report="/Users/kaushik/Code/.claude/code-reviews/MR-1234-review.md",
            draft_id="dr_1",
            now=t0,
        )

        # Same head_sha is already reviewed
        chk2 = state.check_mr(
            self.db,
            "butlerinc/butler",
            1234,
            "sha_v1",
            reviews_dir=str(self.reviews_dir),
        )
        self.assertTrue(chk2["already_reviewed"])
        self.assertFalse(chk2["head_changed"])
        self.assertEqual(len(chk2["linked_asks"]), 1)

        # New head_sha triggers re-review
        chk3 = state.check_mr(
            self.db,
            "butlerinc/butler",
            1234,
            "sha_v2",
            reviews_dir=str(self.reviews_dir),
        )
        self.assertFalse(chk3["already_reviewed"])
        self.assertTrue(chk3["head_changed"])
        self.assertEqual(chk3["latest_review"]["head_sha"], "sha_v1")

        # Finish with valid evidence
        ev_path = self.runs_dir / f"{token}.json"
        ev_path.write_text(json.dumps(make_evidence()))
        fin = state.finish(
            self.db, token, "complete", str(ev_path), runs_dir=self.runs_dir, now=t0
        )
        self.assertTrue(fin["checkpoint_advanced"])
        self.assertEqual(fin["consecutive_failures"], 0)

    def test_auto_archive_only_archives_quiet_complete_and_busy_runs(self):
        calls = []

        def fake_archive():
            calls.append("archived")
            return {"archived": True, "conversation_id": "conv-1"}

        t0 = datetime(2026, 12, 10, 18, 0, tzinfo=timezone.utc)
        ev_path = self.runs_dir / "ev.json"

        # Quiet complete run -> archived
        ev_path.write_text(json.dumps(make_evidence()))
        r1 = state.start(self.db, "mr-review-queue", now=t0)
        res1 = state.finish(
            self.db,
            r1["token"],
            "complete",
            str(ev_path),
            runs_dir=self.runs_dir,
            now=t0,
            auto_archive=True,
            archive_fn=fake_archive,
        )
        self.assertTrue(res1["conversation_archived"])
        self.assertEqual(len(calls), 1)

        # Run with a completed review -> NOT archived
        ev_rev = make_evidence()
        ev_rev["reviews_completed"] = ["!1234"]
        ev_path.write_text(json.dumps(ev_rev))
        t1 = t0 + timedelta(minutes=30)
        r2 = state.start(self.db, "mr-review-queue", now=t1)
        res2 = state.finish(
            self.db,
            r2["token"],
            "complete",
            str(ev_path),
            runs_dir=self.runs_dir,
            now=t1,
            auto_archive=True,
            archive_fn=fake_archive,
        )
        self.assertFalse(res2["conversation_archived"])
        self.assertEqual(len(calls), 1)

        # Busy run -> archived
        t2 = t1 + timedelta(minutes=30)
        r3 = state.start(self.db, "mr-review-queue", now=t2)
        busy = state.start(
            self.db,
            "mr-review-queue",
            now=t2,
            auto_archive=True,
            archive_fn=fake_archive,
        )
        self.assertEqual(busy["status"], "busy")
        self.assertTrue(busy["conversation_archived"])
        self.assertEqual(len(calls), 2)
        ev_path.write_text(json.dumps(make_evidence()))
        state.finish(self.db, r3["token"], "complete", str(ev_path), now=t2)

    def _gitlab_state(self, **overrides):
        base = {
            "project": "butlerinc/butler",
            "mr_iid": 30177,
            "title": "Sample MR",
            "state": "opened",
            "draft": False,
            "web_url": "https://gitlab.com/butlerinc/butler/-/merge_requests/30177",
            "author": "jones.sabino",
            "head_sha": "f5e82022d6719efc73dfc308f5c906de3adfd527",
            "base_sha": "8c3bb381fbcd35365488aa2ef5d18f521c67b471",
            "head_pushed_at": "2026-12-11T22:15:15Z",
            "approved": False,
            "approvals_left": 1,
            "approved_by": [],
            "approval_rules": [
                {
                    "name": "All Members",
                    "type": "ANY_APPROVER",
                    "approved": False,
                    "approvals_required": 1,
                    "approved_by": [],
                    "eligible_approvers": [],
                }
            ],
            "reviewer_state": {
                "username": "k15n",
                "approved": False,
                "review_state": "UNREVIEWED",
            },
            "reviewer_actions": {
                "approved_at": None,
                "unapproved_at": None,
                "last_comment_at": None,
                "last_rerequest_at": None,
            },
        }
        base.update(overrides)
        return base

    def test_precheck_skips_when_already_approved_by_reviewer_even_on_new_push(self):
        gl = self._gitlab_state(
            head_sha="cfc697d85cbe7305142ffbe7d585a91ed23210fd",
            head_pushed_at="2026-12-11T22:35:52Z",
            approved=True,
            approvals_left=0,
            approved_by=["k15n"],
            reviewer_state={
                "username": "k15n",
                "approved": True,
                "review_state": "APPROVED",
            },
            reviewer_actions={
                "approved_at": "2026-12-11T21:46:49Z",
                "unapproved_at": None,
                "last_comment_at": None,
                "last_rerequest_at": None,
            },
        )
        # No Slack ask and no GitLab re-request -> skip
        res = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            30177,
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl,
        )
        self.assertEqual(res["action"], "skip")
        self.assertEqual(res["skip_reason"], "already_approved_by_reviewer")

        # Older Slack ask (before approval) -> still skip
        res_old_ask = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            30177,
            has_slack_ask=True,
            slack_ask_ts="2026-12-11T21:05:44Z",
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl,
        )
        self.assertEqual(res_old_ask["action"], "skip")
        self.assertEqual(res_old_ask["skip_reason"], "already_approved_by_reviewer")

        # Newer Slack ask (after approval) -> review
        res_new_ask = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            30177,
            has_slack_ask=True,
            slack_ask_ts="2026-12-11T22:40:00Z",
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl,
        )
        self.assertEqual(res_new_ask["action"], "review")

        # GitLab re-request after approval -> review
        gl_rereq = dict(gl)
        gl_rereq["reviewer_actions"] = dict(
            gl["reviewer_actions"], last_rerequest_at="2026-12-11T22:36:00Z"
        )
        res_rereq = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            30177,
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl_rereq,
        )
        self.assertEqual(res_rereq["action"], "review")

    def test_precheck_skips_when_already_approved_by_others_unless_slack_ask_or_codeowner(self):
        gl = self._gitlab_state(
            mr_iid=28799,
            head_sha="a959c2f7c8f128e7c7f3b3f0bf0a327edf02fa54",
            approved=True,
            approvals_left=0,
            approved_by=["zhengguang.chen1"],
            approval_rules=[
                {
                    "name": "All Members",
                    "type": "ANY_APPROVER",
                    "approved": True,
                    "approvals_required": 1,
                    "approved_by": ["zhengguang.chen1"],
                    "eligible_approvers": [],
                }
            ],
        )
        # No Slack ask -> skip
        res = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            28799,
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl,
        )
        self.assertEqual(res["action"], "skip")
        self.assertEqual(res["skip_reason"], "already_approved_by_others")

        # Explicit Slack ask to Kaushik -> review
        res_ask = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            28799,
            has_slack_ask=True,
            slack_ask_ts="2026-12-11T22:20:00Z",
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl,
        )
        self.assertEqual(res_ask["action"], "review")

        # Unsatisfied CODEOWNERS rule requiring k15n -> review
        gl_co = dict(
            gl,
            approved=False,
            approvals_left=1,
            approval_rules=gl["approval_rules"]
            + [
                {
                    "name": "integrations/",
                    "type": "CODE_OWNER",
                    "approved": False,
                    "approvals_required": 1,
                    "approved_by": [],
                    "eligible_approvers": ["k15n"],
                }
            ],
        )
        res_co = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            28799,
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl_co,
        )
        self.assertEqual(res_co["action"], "review")

    def test_local_report_reuse_and_backfill(self):
        sha = "111122223333444455556666777788889999aaaa"
        report = self.reviews_dir / "MR-30200-review.md"
        report.write_text(
            "\n".join(
                [
                    "# MR !30200: Example change",
                    "",
                    "- **Project:** `butlerinc/butler`",
                    f"- **Previous reviewed revision:** `0000000000000000000000000000000000000000`",
                    f"- **Revision:** `{sha}` against `bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb`",
                    "- **Verdict:** Approve with nits (High confidence)",
                    "",
                    "## Summary",
                    "Looks good.",
                ]
            )
        )
        gl = self._gitlab_state(mr_iid=30200, head_sha=sha)

        # Without Slack ask -> skip using local report
        res = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            30200,
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl,
        )
        self.assertEqual(res["action"], "skip")
        self.assertEqual(res["skip_reason"], "already_reviewed_local_report")
        self.assertEqual(res["existing_review"]["report_path"], str(report))
        self.assertEqual(res["existing_review"]["verdict"], "Approve with nits")
        self.assertTrue(res["should_backfill_ledger"])

        # With Slack ask + backfill_token -> reuse_report and backfill SQLite
        t0 = datetime(2026, 12, 11, 22, 0, tzinfo=timezone.utc)
        token = state.start(self.db, "mr-review-queue", now=t0)["token"]
        res_ask = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            30200,
            has_slack_ask=True,
            slack_ask_ts="2026-12-11T22:20:00Z",
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl,
            backfill_token=token,
            now=t0,
        )
        self.assertEqual(res_ask["action"], "reuse_report")
        self.assertTrue(res_ask["backfilled_ledger"])
        chk = state.check_mr(
            self.db, "butlerinc/butler", 30200, sha, reviews_dir=""
        )
        self.assertTrue(chk["already_reviewed"])
        self.assertEqual(chk["exact_review"]["verdict"], "Approve with nits")

    def test_precheck_skips_when_reviewer_commented_on_head_or_ignored(self):
        gl = self._gitlab_state(
            mr_iid=30300,
            head_sha="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            head_pushed_at="2026-12-11T20:00:00Z",
            reviewer_actions={
                "approved_at": None,
                "unapproved_at": None,
                "last_comment_at": "2026-12-11T20:10:00Z",
                "last_rerequest_at": None,
            },
        )
        res = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            30300,
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl,
        )
        self.assertEqual(res["action"], "skip")
        self.assertEqual(res["skip_reason"], "reviewer_acted_on_head")

        # New push after comment -> review
        gl_pushed = dict(
            gl,
            head_sha="bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
            head_pushed_at="2026-12-11T20:20:00Z",
        )
        res2 = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            30300,
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl_pushed,
        )
        self.assertEqual(res2["action"], "review")

        # Explicitly ignored MR -> skip until newer ask
        state.ignore_mr(
            self.db,
            "butlerinc/butler",
            30300,
            reason="Owned by another reviewer",
            now=datetime(2026, 12, 11, 20, 25, tzinfo=timezone.utc),
        )
        res_ign = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            30300,
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl_pushed,
        )
        self.assertEqual(res_ign["action"], "skip")
        self.assertEqual(res_ign["skip_reason"], "ignored_in_ledger")

        # Newer Slack ask overrides ignore
        res_override = state.precheck_mr(
            self.db,
            "butlerinc/butler",
            30300,
            has_slack_ask=True,
            slack_ask_ts="2026-12-11T20:30:00Z",
            reviews_dir=str(self.reviews_dir),
            gitlab_fetcher=lambda *a, **kw: gl_pushed,
        )
        self.assertEqual(res_override["action"], "review")

        # Unignore works
        unign = state.unignore_mr(self.db, "butlerinc/butler", 30300)
        self.assertTrue(unign["removed"])


if __name__ == "__main__":
    unittest.main()
