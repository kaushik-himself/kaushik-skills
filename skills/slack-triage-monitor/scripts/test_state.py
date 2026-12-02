"""Focused regression checks for the monitor's persistence and lease boundaries."""

import tempfile
import unittest
import json
from pathlib import Path

import state


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.db = state.connect(str(Path(self.directory.name) / "state.sqlite3"))
        self.evidence = Path(self.directory.name) / "evidence.md"
        self.evidence.write_text(json.dumps({
            "lanes": {lane: {"complete": True, "pages_exhausted": True,
                             "queries": ["on:2026-11-04"], "validation": "Fixture history cross-check"}
                      for lane in ("im", "mpim", "mentions")},
            "pending_reviewed": True, "ownership_sweep_complete": True,
        }))

    def tearDown(self):
        self.db.close()
        self.directory.cleanup()

    def test_parallel_shards_cannot_both_claim_a_run(self):
        first = state.start(self.db, "work", "2026-11-04T21:00:00Z")
        second = state.start(self.db, "off", "2026-11-04T21:01:00Z")
        self.assertEqual(first["status"], "started")
        self.assertEqual(second["status"], "busy")

    def test_incomplete_scan_does_not_advance_checkpoint_or_drop_blocked_ask(self):
        run = state.start(self.db, "work", "2026-11-04T21:00:00Z")
        state.record(self.db, run["token"], "C1", "123.4", "blocked_existing_draft",
                     "https://example.test/slack", "Existing attached draft")
        state.finish(self.db, run["token"], "incomplete", str(self.evidence))
        self.assertIsNone(self.db.execute("SELECT value FROM meta WHERE key='last_success'").fetchone())
        self.assertEqual(self.db.execute("SELECT status FROM asks").fetchone()[0], "blocked_existing_draft")

    def test_new_day_sweeps_seven_days_and_same_day_still_covers_24_hours(self):
        first = state.start(self.db, "work", "2026-11-04T21:00:00Z")
        self.assertEqual(first["scan_from"], "2026-10-28T21:00:00Z")
        state.finish(self.db, first["token"], "complete", str(self.evidence))
        second = state.start(self.db, "off", "2026-11-04T22:00:00Z")
        self.assertEqual(second["scan_from"], "2026-11-03T22:00:00Z")
        self.assertFalse(second["daily_reconciliation"])

    def test_expired_worker_cannot_overwrite_new_lease_state(self):
        first = state.start(self.db, "work", "2026-11-04T21:00:00Z")
        self.db.execute("UPDATE lease SET expires=0")
        self.db.commit()
        state.start(self.db, "off", "2026-11-04T22:00:00Z")
        with self.assertRaises(ValueError):
            state.record(self.db, first["token"], "C1", "123.4", "resolved",
                         "https://example.test/slack", "Stale worker")

    def test_incomplete_evidence_cannot_claim_success(self):
        run = state.start(self.db, "work", "2026-11-04T21:00:00Z")
        self.evidence.write_text("{}")
        with self.assertRaises(ValueError):
            state.finish(self.db, run["token"], "complete", str(self.evidence))
        self.assertIsNone(self.db.execute("SELECT value FROM meta WHERE key='last_success'").fetchone())

    def test_delayed_heartbeat_cannot_move_checkpoint_backward(self):
        first = state.start(self.db, "work", "2026-11-04T21:00:00Z")
        state.finish(self.db, first["token"], "complete", str(self.evidence))
        delayed = state.start(self.db, "off", "2026-11-03T21:00:00Z")
        state.finish(self.db, delayed["token"], "complete", str(self.evidence))
        meta = dict(self.db.execute("SELECT key, value FROM meta").fetchall())
        self.assertEqual(meta["last_success"], "2026-11-04T21:00:00Z")
        self.assertEqual(meta["last_daily_sweep"], "2026-11-04")


if __name__ == "__main__":
    unittest.main()
