#!/usr/bin/env python3
"""List, validate, and install local skill subsets without overwriting destinations."""

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def load_catalog(root):
    return json.loads((root / "sources.json").read_text())["skills"]


def resolve_skills(catalog, requested):
    ordered = []
    visiting = set()
    visited = set()

    def visit(name):
        if name not in catalog:
            raise ValueError(f"Unknown skill: {name}")
        if name in visiting:
            raise ValueError(f"Dependency cycle at {name}")
        if name in visited:
            return
        visiting.add(name)
        for dependency in catalog[name]["requires_skills"]:
            visit(dependency)
        visiting.remove(name)
        visited.add(name)
        ordered.append(name)

    for name in requested:
        visit(name)
    return ordered


def profile_skills(root, name):
    if not re.fullmatch(r"[a-z0-9-]+", name):
        raise ValueError(f"Invalid profile name: {name}")
    path = root / "profiles" / f"{name}.json"
    if not path.is_file():
        raise ValueError(f"Unknown profile: {name}")
    return json.loads(path.read_text())["skills"]


def validate(root, catalog, check_import=False):
    skill_root = root / "skills"
    directories = {path.name for path in skill_root.iterdir() if path.is_dir()}
    if directories != set(catalog):
        raise ValueError("The catalog and skill directories differ")
    file_count = 0
    for name, metadata in catalog.items():
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
            raise ValueError(f"Invalid skill name: {name}")
        directory = skill_root / name
        content = (directory / "SKILL.md").read_text()
        match = re.match(r"\A---\n(.*?)\n---(?:\n|$)", content, re.DOTALL)
        if not match:
            raise ValueError(f"Missing frontmatter: {name}")
        fields = dict(re.findall(r"^([a-z_-]+):[ \t]*(.*)$", match[1], re.MULTILINE))
        if fields.get("name") != name or not fields.get("description", "").strip():
            raise ValueError(f"Invalid name or description: {name}")
        resolve_skills(catalog, [name])
        paths = list(directory.rglob("*"))
        if directory.is_symlink() or any(path.is_symlink() for path in paths):
            raise ValueError(f"Canonical skill contains a symlink: {name}")
        files = {str(path.relative_to(directory)): path for path in paths if path.is_file()}
        file_count += len(files)
        if check_import:
            imported = {entry["path"]: entry["sha256"] for entry in metadata["import_files"]}
            if set(files) != set(imported):
                raise ValueError(f"File inventory differs from the initial import: {name}")
            for relative, expected in imported.items():
                if hashlib.sha256(files[relative].read_bytes()).hexdigest() != expected:
                    raise ValueError(f"File differs from the initial import: {name}/{relative}")
    profiles = list((root / "profiles").glob("*.json"))
    for path in profiles:
        requested = profile_skills(root, path.stem)
        if not requested:
            raise ValueError(f"Empty profile: {path.stem}")
        resolve_skills(catalog, requested)
    print(f"Validated {len(catalog)} skills, {file_count} skill files, and {len(profiles)} profiles")


def install(root, catalog, requested, destination, copy=False, dry_run=False):
    names = resolve_skills(catalog, requested)
    destination = destination.expanduser().resolve()
    source_root = (root / "skills").resolve()
    if destination == source_root or source_root in destination.parents:
        raise ValueError("The installation destination must be outside the canonical skills directory")
    plans = []
    for name in names:
        source = source_root / name
        target = destination / name
        if not (source / "SKILL.md").is_file():
            raise ValueError(f"Missing source skill: {name}")
        if target.is_symlink() and target.resolve() == source:
            plans.append(("skip", source, target))
        elif target.exists() or target.is_symlink():
            raise ValueError(f"Destination conflict; no skills were installed: {target}")
        else:
            plans.append(("copy" if copy else "link", source, target))
    if not dry_run:
        destination.mkdir(parents=True, exist_ok=True)
    for action, source, target in plans:
        print(f"{'Would ' if dry_run else ''}{action}: {target}")
        if dry_run or action == "skip":
            continue
        if copy:
            shutil.copytree(source, target)
        else:
            target.symlink_to(source, target_is_directory=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    check = commands.add_parser("validate")
    check.add_argument("--check-import", action="store_true")
    setup = commands.add_parser("install")
    setup.add_argument("--profile", action="append", default=[])
    setup.add_argument("--skill", action="append", default=[])
    setup.add_argument("--dest", type=Path, required=True)
    setup.add_argument("--copy", action="store_true")
    setup.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        catalog = load_catalog(ROOT)
        if args.command == "list":
            for name, metadata in catalog.items():
                print(f"{name}: {metadata['summary']}")
        elif args.command == "validate":
            validate(ROOT, catalog, args.check_import)
        else:
            requested = list(args.skill)
            for profile in args.profile:
                requested.extend(profile_skills(ROOT, profile))
            if not requested:
                parser.error("Select at least one --profile or --skill")
            install(ROOT, catalog, requested, args.dest, args.copy, args.dry_run)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
