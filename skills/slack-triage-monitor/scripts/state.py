"""Shared local state and leases for the three Slack triage schedules."""

import argparse
import json
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


DEFAULT_DB = "/Users/kaushik/.codex/automation-state/slack-triage/state.sqlite3"
PACIFIC = ZoneInfo("America/Los_Angeles")
LEASE_SECONDS = 14400
STATUSES = ("open", "blocked_existing_draft", "blocked_access", "drafted", "resolved")


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def iso(value):
    return value.isoformat().replace("+00:00", "Z")


def connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS runs (
            token TEXT PRIMARY KEY, owner TEXT, started_at TEXT, until_at TEXT,
            scan_from TEXT, reconciliation INTEGER, status TEXT, evidence TEXT);
        CREATE TABLE IF NOT EXISTS lease (
            singleton INTEGER PRIMARY KEY CHECK(singleton=1), token TEXT, expires REAL);
        CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS asks (
            channel TEXT, parent TEXT, status TEXT, link TEXT, reason TEXT,
            report TEXT, draft_id TEXT, updated_at TEXT,
            PRIMARY KEY(channel, parent));
    """)
    return db


def start(db, owner, at):
    now = datetime.now(timezone.utc)
    until = parse_time(at)
    db.execute("BEGIN IMMEDIATE")
    lease = db.execute("SELECT * FROM lease").fetchone()
    if lease and lease["expires"] > now.timestamp():
        db.rollback()
        return {"status": "busy", "holder": lease["token"]}
    meta = dict(db.execute("SELECT key, value FROM meta").fetchall())
    reconciliation = meta.get("last_daily_sweep") != until.astimezone(PACIFIC).date().isoformat()
    scan_from = until - timedelta(days=7 if reconciliation else 1)
    if meta.get("last_success"):
        scan_from = min(scan_from, parse_time(meta["last_success"]) - timedelta(hours=2))
    token = secrets.token_hex(16)
    db.execute("INSERT INTO runs VALUES (?,?,?,?,?,?,?,?)",
               (token, owner, iso(now), iso(until), iso(scan_from),
                int(reconciliation), "running", None))
    db.execute("INSERT OR REPLACE INTO lease VALUES (1,?,?)",
               (token, now.timestamp() + LEASE_SECONDS))
    db.commit()
    return {"status": "started", "token": token, "scan_from": iso(scan_from),
            "scan_until": iso(until), "daily_reconciliation": reconciliation,
            "timezone": str(PACIFIC)}


def require_lease(db, token):
    row = db.execute("SELECT * FROM lease WHERE token=?", (token,)).fetchone()
    if not row or row["expires"] <= datetime.now(timezone.utc).timestamp():
        raise ValueError("No live lease for this run. Stop writes and acquire a new run.")


def record(db, token, channel, parent, status, link, reason, report=None, draft_id=None):
    db.execute("BEGIN IMMEDIATE")
    require_lease(db, token)
    db.execute("""
        INSERT INTO asks VALUES (?,?,?,?,?,?,?,?)
        ON CONFLICT(channel,parent) DO UPDATE SET
            status=excluded.status, link=excluded.link, reason=excluded.reason,
            report=COALESCE(excluded.report,asks.report),
            draft_id=COALESCE(excluded.draft_id,asks.draft_id), updated_at=excluded.updated_at
    """, (channel, parent, status, link, reason, report, draft_id,
          iso(datetime.now(timezone.utc))))
    db.commit()
    return {"status": "recorded", "channel": channel, "parent": parent}


def finish(db, token, status, evidence):
    if not Path(evidence).is_file():
        raise ValueError("Write the local coverage evidence before finishing the run.")
    if status == "complete":
        data = json.loads(Path(evidence).read_text())
        for lane in ("im", "mpim", "mentions"):
            item = data.get("lanes", {}).get(lane, {})
            if not (item.get("complete") is True and item.get("pages_exhausted") is True
                    and item.get("queries") and item.get("validation")):
                raise ValueError("Each lane needs complete pagination, queries, and independent validation.")
        if data.get("pending_reviewed") is not True:
            raise ValueError("Review and retain pending asks before advancing coverage.")
    db.execute("BEGIN IMMEDIATE")
    require_lease(db, token)
    run = db.execute("SELECT * FROM runs WHERE token=?", (token,)).fetchone()
    if status == "complete":
        if run["reconciliation"] and data.get("ownership_sweep_complete") is not True:
            raise ValueError("Complete the daily ownership sweep before advancing coverage.")
        meta = dict(db.execute("SELECT key, value FROM meta").fetchall())
        previous = meta.get("last_success")
        boundary = max(parse_time(previous), parse_time(run["until_at"])) if previous else parse_time(run["until_at"])
        db.execute("INSERT OR REPLACE INTO meta VALUES ('last_success',?)", (iso(boundary),))
        if run["reconciliation"]:
            day = parse_time(run["until_at"]).astimezone(PACIFIC).date().isoformat()
            db.execute("INSERT OR REPLACE INTO meta VALUES ('last_daily_sweep',?)",
                       (max(day, meta.get("last_daily_sweep", day)),))
    db.execute("UPDATE runs SET status=?, evidence=? WHERE token=?", (status, evidence, token))
    db.execute("DELETE FROM lease WHERE token=?", (token,))
    db.commit()
    return {"status": status, "checkpoint_advanced": status == "complete"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=DEFAULT_DB)
    sub = parser.add_subparsers(dest="command", required=True)
    begin = sub.add_parser("start")
    begin.add_argument("owner")
    begin.add_argument("at")
    add = sub.add_parser("record")
    add.add_argument("token")
    add.add_argument("channel")
    add.add_argument("parent")
    add.add_argument("status", choices=STATUSES)
    add.add_argument("--link", required=True)
    add.add_argument("--reason", required=True)
    add.add_argument("--report")
    add.add_argument("--draft-id")
    end = sub.add_parser("finish")
    end.add_argument("token")
    end.add_argument("status", choices=("complete", "incomplete"))
    end.add_argument("--evidence", required=True)
    renew = sub.add_parser("renew")
    renew.add_argument("token")
    sub.add_parser("pending")
    sub.add_parser("runs")
    args = parser.parse_args()
    with connect(args.db) as db:
        if args.command == "start":
            result = start(db, args.owner, args.at)
        elif args.command == "record":
            result = record(db, args.token, args.channel, args.parent, args.status,
                            args.link, args.reason, args.report, args.draft_id)
        elif args.command == "finish":
            result = finish(db, args.token, args.status, args.evidence)
        elif args.command == "renew":
            db.execute("BEGIN IMMEDIATE")
            require_lease(db, args.token)
            db.execute("UPDATE lease SET expires=? WHERE token=?",
                       (datetime.now(timezone.utc).timestamp() + LEASE_SECONDS, args.token))
            db.commit()
            result = {"status": "renewed"}
        elif args.command == "pending":
            result = [dict(row) for row in db.execute("SELECT * FROM asks WHERE status!='resolved' ORDER BY updated_at")]
        else:
            result = [dict(row) for row in db.execute("SELECT * FROM runs ORDER BY started_at DESC LIMIT 20")]
    print(json.dumps(result))


if __name__ == "__main__":
    main()
