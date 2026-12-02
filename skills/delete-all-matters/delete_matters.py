#!/usr/bin/env python3
"""
Bulk-delete all matters in an Eve org via the public API.

Usage:
    python delete_matters.py --api-key <KEY> [--base-url <URL>] [--dry-run]

Default base URL: https://staging.eve.legal/api/v1
"""

import argparse
import sys
import urllib.request
import urllib.error
import json
from typing import Optional, Tuple


def make_request(method: str, url: str, api_key: str) -> Tuple[int, Optional[dict]]:
    req = urllib.request.Request(url, method=method)
    req.add_header("Authorization", f"Bearer {api_key}")
    req.add_header("Accept", "application/json")
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read()
            if body:
                return resp.status, json.loads(body)
            return resp.status, None
    except urllib.error.HTTPError as e:
        body = e.read()
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, {"error": body.decode(errors="replace")}


def list_all_matters(base_url: str, api_key: str) -> list[dict]:
    matters = []
    after_id = None
    page = 0

    while True:
        page += 1
        url = f"{base_url}/matters?limit=100&state=ALL&sortBy=CREATED_AT&sortOrder=Asc"
        if after_id:
            url += f"&afterId={after_id}"

        status, data = make_request("GET", url, api_key)
        if status != 200 or data is None:
            print(f"  ERROR listing matters (page {page}): HTTP {status} — {data}", file=sys.stderr)
            sys.exit(1)

        items = data.get("items", [])
        matters.extend(items)
        total = data.get("totalCount", "?")
        print(f"  Fetched page {page}: {len(items)} items (total so far: {len(matters)}/{total})")

        if not data.get("hasNext") or not items:
            break
        after_id = items[-1]["id"]

    return matters


def delete_matter(base_url: str, api_key: str, external_id: str) -> Tuple[bool, str]:
    url = f"{base_url}/matters/{urllib.request.quote(str(external_id), safe='')}"
    status, data = make_request("DELETE", url, api_key)
    if status == 204:
        return True, ""
    return False, f"HTTP {status}: {data}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Delete all matters via Eve public API")
    parser.add_argument("--api-key", required=True, help="Bearer API key")
    parser.add_argument(
        "--base-url",
        default="https://staging.eve.legal/api/v1",
        help="API base URL (default: staging)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List matters but do not delete them",
    )
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    print(f"Target: {base_url}")
    if args.dry_run:
        print("Mode: DRY RUN (no deletions)\n")
    else:
        print("Mode: LIVE (will delete)\n")

    print("Listing all matters...")
    matters = list_all_matters(base_url, args.api_key)
    print(f"\nFound {len(matters)} matter(s) total.\n")

    if not matters:
        print("Nothing to do.")
        return

    deleted = 0
    skipped = 0
    failed = 0

    for matter in matters:
        name = matter.get("name", "<unnamed>")
        external_id = matter.get("externalId")
        eve_id = matter.get("id")

        if external_id is None:
            print(f"  SKIP  {name!r} (id={eve_id}) — null externalId, not deletable via API")
            skipped += 1
            continue

        if args.dry_run:
            print(f"  WOULD DELETE  {name!r} (externalId={external_id})")
            deleted += 1
            continue

        ok, err = delete_matter(base_url, args.api_key, external_id)
        if ok:
            print(f"  DELETED  {name!r} (externalId={external_id})")
            deleted += 1
        else:
            print(f"  FAILED   {name!r} (externalId={external_id}) — {err}")
            failed += 1

    action = "would delete" if args.dry_run else "deleted"
    print(f"\nDone.  ✓ {action} {deleted}  ⚠ skipped {skipped} (null externalId)  ✗ failed {failed}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
