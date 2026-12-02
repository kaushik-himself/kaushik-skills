#!/usr/bin/env python3
"""Create one positioned, unpublished GitLab merge-request draft note."""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import quote


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-id", required=True, help="Numeric project ID or path_with_namespace"
    )
    parser.add_argument("--mr-iid", required=True, type=int)
    parser.add_argument("--base-sha", required=True)
    parser.add_argument("--start-sha", required=True)
    parser.add_argument("--head-sha", required=True)
    parser.add_argument("--old-path", required=True)
    parser.add_argument("--new-path", required=True)
    parser.add_argument("--old-line", type=int)
    parser.add_argument("--new-line", type=int)
    parser.add_argument("--note-file", required=True, type=Path)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--confirm-create-draft", action="store_true")
    return parser.parse_args()


def build_payload(args: argparse.Namespace) -> dict[str, object]:
    if args.old_line is None and args.new_line is None:
        raise ValueError("provide --old-line, --new-line, or both")
    if args.old_line is not None and args.old_line < 1:
        raise ValueError("--old-line must be positive")
    if args.new_line is not None and args.new_line < 1:
        raise ValueError("--new-line must be positive")

    note = args.note_file.read_text(encoding="utf-8").strip()
    if not note:
        raise ValueError("--note-file is empty")

    position: dict[str, object] = {
        "base_sha": args.base_sha,
        "start_sha": args.start_sha,
        "head_sha": args.head_sha,
        "position_type": "text",
        "old_path": args.old_path,
        "new_path": args.new_path,
    }
    if args.old_line is not None:
        position["old_line"] = args.old_line
    if args.new_line is not None:
        position["new_line"] = args.new_line

    return {"note": note, "position": position}


def main() -> int:
    args = parse_args()
    payload = build_payload(args)

    if args.dry_run:
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0
    if not args.confirm_create_draft:
        raise SystemExit("refusing to create a draft without --confirm-create-draft")

    project = quote(str(args.project_id), safe="")
    endpoint = f"projects/{project}/merge_requests/{args.mr_iid}/draft_notes"
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", encoding="utf-8", delete=False
        ) as handle:
            json.dump(payload, handle)
            temp_path = Path(handle.name)

        completed = subprocess.run(
            [
                "glab",
                "api",
                endpoint,
                "--method",
                "POST",
                "--input",
                str(temp_path),
                "--header",
                "Content-Type: application/json",
            ],
            check=False,
            text=True,
        )
        return completed.returncode
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
