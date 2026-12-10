"""Regression tests for Slack triage persistence, incremental windows, leases, and pruning."""

import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import state


def make_valid_evidence(active_oncall=None, mention_queries=None):
    active_oncall = active_oncall or []
    return {
        "lanes": {
            "dm_and_mpim": {
                "complete": True,
                "pages_exhausted": True,
                "queries": [{"search_query": "to:me", "filter_date_on": "2026-12-09"}],
                "validation": "Cross-checked against conversations_unreads.",
            },
            "mentions": {
                "complete": True,
                "pages_exhausted": True,
                "queries": mention_queries
                or [{"search_query": "<@U0A3Q93B1SM>", "filter_date_on": "2026-12-09"}],
                "validation": "Pages exhausted and active channels cross-checked.",
            },
            "participated_threads": {
                "complete": True,
                "pages_exhausted": True,
                "queries": [
                    {
                        "filter_threads_only": True,
                        "filter_users_with": "U0A3Q93B1SM",
                        "filter_date_on": "2026-12-09",
                    }
                ],
                "validation": "Pages exhausted.",
            },
            "unreads_canary": {
                "complete": True,
                "pages_exhausted": True,
                "queries": [{"channel_types": "dm"}, {"channel_types": "group_dm"}],
                "validation": "0 unrecovered unread omissions.",
            },
            "oncall_mentions": {
                "complete": True,
                "pages_exhausted": True,
                "active_oncall_groups": active_oncall,
                "queries": (
                    [{"search_query": g, "filter_date_on": "2026-12-09"} for g in active_oncall]
                ),
                "validation": (
                    "Checked active oncall groups."
                    if active_oncall
                    else "Not rotated into any oncall usergroup."
                ),
            },
        },
        "pending_reviewed": True,
    }


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.runs_dir = self.root / "runs"
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self.db = state.connect(str(self.root / "state.sqlite3"))
        self.evidence = self.runs_dir / "evidence.json"
        self.evidence.write_text(json.dumps(make_valid_evidence()))
        self.t0 = datetime(2026, 12, 9, 17, 0, 0, tzinfo=timezone.utc)  # 09:00 PT

    def tearDown(self):
        self.db.close()
        self.directory.cleanup()

    def test_parallel_shards_cannot_both_claim_a_run(self):
        first = state.start(self.db, "work", state.iso(self.t0), now=self.t0)
        second = state.start(
            self.db,
            "off",
            state.iso(self.t0 + timedelta(minutes=1)),
            now=self.t0 + timedelta(minutes=1),
        )
        self.assertEqual(first["status"], "started")
        self.assertEqual(second["status"], "busy")

    def test_cold_start_uses_two_hours_and_incremental_uses_five_minute_overlap(self):
        first = state.start(self.db, "work", state.iso(self.t0), now=self.t0)
        self.assertEqual(first["scan_from"], state.iso(self.t0 - timedelta(hours=2)))
        self.assertEqual(first["local_dates"], ["2026-12-09"])
        state.finish(self.db, first["token"], "complete", str(self.evidence), now=self.t0)

        t1 = self.t0 + timedelta(minutes=15)
        second = state.start(self.db, "work", state.iso(t1), now=t1)
        self.assertEqual(second["scan_from"], state.iso(self.t0 - timedelta(minutes=5)))
        self.assertEqual(second["scan_until"], state.iso(t1))

    def test_wake_from_sleep_stale_heartbeat_clamps_scan_until_to_now(self):
        stale_heartbeat = self.t0 - timedelta(hours=12)
        run = state.start(self.db, "off", state.iso(stale_heartbeat), now=self.t0)
        self.assertEqual(run["heartbeat_at"], state.iso(stale_heartbeat))
        self.assertEqual(run["scan_until"], state.iso(self.t0))

    def test_expired_lease_reclaims_and_marks_prior_run_abandoned(self):
        first = state.start(self.db, "work", state.iso(self.t0), now=self.t0)
        later = self.t0 + timedelta(minutes=16)
        second = state.start(self.db, "work", state.iso(later), now=later)
        self.assertEqual(second["status"], "started")
        self.assertEqual(second["reclaimed_abandoned"], first["token"])
        self.assertEqual(second["consecutive_failures"], 1)

        prev_status = self.db.execute(
            "SELECT status FROM runs WHERE token=?", (first["token"],)
        ).fetchone()[0]
        self.assertEqual(prev_status, "abandoned")

        with self.assertRaises(ValueError):
            state.record(
                self.db,
                first["token"],
                "C1",
                "123.4",
                "resolved",
                "https://example.test/slack",
                "Stale worker",
                now=later,
            )

    def test_incomplete_scan_keeps_checkpoint_and_triggers_alert_after_three_failures(self):
        for i in range(3):
            ti = self.t0 + timedelta(minutes=15 * i)
            run = state.start(self.db, "work", state.iso(ti), now=ti)
            res = state.finish(
                self.db, run["token"], "incomplete", str(self.evidence), now=ti
            )
            self.assertFalse(res["checkpoint_advanced"])
            self.assertEqual(res["consecutive_failures"], i + 1)
            self.assertEqual(res["alert_required"], i + 1 >= 3)

        self.assertIsNone(
            self.db.execute("SELECT value FROM meta WHERE key='last_success'").fetchone()
        )

        # Completing a run resets the streak and clears the alert.
        t3 = self.t0 + timedelta(minutes=45)
        run = state.start(self.db, "work", state.iso(t3), now=t3)
        res = state.finish(self.db, run["token"], "complete", str(self.evidence), now=t3)
        self.assertTrue(res["checkpoint_advanced"])
        self.assertEqual(res["consecutive_failures"], 0)
        self.assertFalse(res["alert_required"])

    def test_reason_capped_and_pending_defaults_to_actionable_only(self):
        run = state.start(self.db, "work", state.iso(self.t0), now=self.t0)
        long_reason = "x" * 1200
        rec = state.record(
            self.db,
            run["token"],
            "D1",
            "main",
            "open",
            "https://example.test/dm",
            long_reason,
            now=self.t0,
        )
        self.assertEqual(rec["reason_len"], state.MAX_REASON_CHARS)

        state.record(
            self.db,
            run["token"],
            "C1",
            "111.222",
            "drafted",
            "https://example.test/ch",
            "Draft created.",
            draft_id="Dr123",
            now=self.t0,
        )
        actionable = state.list_pending(self.db)
        self.assertEqual(len(actionable), 1)
        self.assertEqual(actionable[0]["channel"], "D1")
        self.assertTrue(actionable[0]["reason"].endswith("..."))

        all_open = state.list_pending(self.db, include_all=True)
        self.assertEqual(len(all_open), 2)

    def test_prune_archives_stale_drafts_and_removes_old_run_files(self):
        old_t = self.t0 - timedelta(days=20)
        run = state.start(self.db, "work", state.iso(old_t), now=old_t)
        state.record(
            self.db,
            run["token"],
            "C1",
            "100.1",
            "drafted",
            "https://example.test/old",
            "Old draft",
            draft_id="DrOld",
            now=old_t,
        )
        old_file = self.runs_dir / "old-run.json"
        old_file.write_text("{}")
        os.utime(old_file, (old_t.timestamp(), old_t.timestamp()))

        state.finish(
            self.db,
            run["token"],
            "complete",
            str(self.evidence),
            runs_dir=self.runs_dir,
            now=old_t,
        )

        # Now run a finish 20 days later — old draft and old file should be pruned.
        run2 = state.start(self.db, "work", state.iso(self.t0), now=self.t0)
        res = state.finish(
            self.db,
            run2["token"],
            "complete",
            str(self.evidence),
            runs_dir=self.runs_dir,
            now=self.t0,
        )
        self.assertEqual(res["pruned"]["archived_drafts"], 1)
        self.assertEqual(res["pruned"]["deleted_run_files"], 1)
        self.assertFalse(old_file.exists())
        st = self.db.execute(
            "SELECT status FROM asks WHERE channel='C1' AND parent='100.1'"
        ).fetchone()[0]
        self.assertEqual(st, "archived_stale")

    def test_rejects_invalid_mention_in_filters_and_missing_oncall_queries(self):
        run = state.start(self.db, "work", state.iso(self.t0), now=self.t0)

        bad_mentions = make_valid_evidence(
            mention_queries=[{"filters": "<@U0A3Q93B1SM> on:2026-12-09"}]
        )
        self.evidence.write_text(json.dumps(bad_mentions))
        with self.assertRaises(ValueError):
            state.finish(self.db, run["token"], "complete", str(self.evidence), now=self.t0)

        bad_oncall = make_valid_evidence(active_oncall=["S0AN5F2G1L4"])
        bad_oncall["lanes"]["oncall_mentions"]["queries"] = []
        self.evidence.write_text(json.dumps(bad_oncall))
        with self.assertRaises(ValueError):
            state.finish(self.db, run["token"], "complete", str(self.evidence), now=self.t0)

    def test_midnight_pt_window_returns_both_calendar_days(self):
        # 2026-12-10T07:58:00Z = 2026-12-09 23:58 PST; +15m crosses into 2026-12-10 PST.
        t_before = datetime(2026, 12, 10, 7, 58, 0, tzinfo=timezone.utc)
        r1 = state.start(self.db, "off", state.iso(t_before), now=t_before)
        state.finish(self.db, r1["token"], "complete", str(self.evidence), now=t_before)

        t_after = t_before + timedelta(minutes=15)
        r2 = state.start(self.db, "off", state.iso(t_after), now=t_after)
        self.assertEqual(r2["local_dates"], ["2026-12-09", "2026-12-10"])

    def test_auto_archive_only_archives_quiet_complete_and_busy_runs(self):
        calls = []

        def fake_archive():
            calls.append("archived")
            return {"archived": True, "conversation_id": "conv-1"}

        # 1. Healthy quiet run -> archived
        r1 = state.start(self.db, "work", state.iso(self.t0), now=self.t0)
        res1 = state.finish(
            self.db,
            r1["token"],
            "complete",
            str(self.evidence),
            now=self.t0,
            auto_archive=True,
            archive_fn=fake_archive,
        )
        self.assertTrue(res1["conversation_archived"])
        self.assertEqual(len(calls), 1)

        # 2. Run with new_drafts -> NOT archived
        t1 = self.t0 + timedelta(minutes=15)
        ev_draft = make_valid_evidence()
        ev_draft["new_drafts"] = ["https://slack.com/archives/C1/p123"]
        self.evidence.write_text(json.dumps(ev_draft))
        r2 = state.start(self.db, "work", state.iso(t1), now=t1)
        res2 = state.finish(
            self.db,
            r2["token"],
            "complete",
            str(self.evidence),
            now=t1,
            auto_archive=True,
            archive_fn=fake_archive,
        )
        self.assertFalse(res2["conversation_archived"])
        self.assertEqual(len(calls), 1)

        # 3. Run with blockers -> NOT archived
        t2 = t1 + timedelta(minutes=15)
        ev_blocker = make_valid_evidence()
        ev_blocker["blockers"] = ["missing_draft_tool"]
        self.evidence.write_text(json.dumps(ev_blocker))
        r3 = state.start(self.db, "work", state.iso(t2), now=t2)
        res3 = state.finish(
            self.db,
            r3["token"],
            "complete",
            str(self.evidence),
            now=t2,
            auto_archive=True,
            archive_fn=fake_archive,
        )
        self.assertFalse(res3["conversation_archived"])
        self.assertEqual(len(calls), 1)

        # 4. Incomplete run -> NOT archived
        t3 = t2 + timedelta(minutes=15)
        self.evidence.write_text(json.dumps(make_valid_evidence()))
        r4 = state.start(self.db, "work", state.iso(t3), now=t3)
        res4 = state.finish(
            self.db,
            r4["token"],
            "incomplete",
            str(self.evidence),
            now=t3,
            auto_archive=True,
            archive_fn=fake_archive,
        )
        self.assertFalse(res4["conversation_archived"])
        self.assertEqual(len(calls), 1)

        # 5. Skipped busy run -> archived
        t4 = t3 + timedelta(minutes=15)
        r5 = state.start(self.db, "work", state.iso(t4), now=t4)
        busy = state.start(
            self.db,
            "work",
            state.iso(t4),
            now=t4,
            auto_archive=True,
            archive_fn=fake_archive,
        )
        self.assertEqual(busy["status"], "busy")
        self.assertTrue(busy["conversation_archived"])
        self.assertEqual(len(calls), 2)
        state.finish(self.db, r5["token"], "complete", str(self.evidence), now=t4)


if __name__ == "__main__":
    unittest.main()
