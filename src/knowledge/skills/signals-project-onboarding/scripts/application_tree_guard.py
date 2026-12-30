#!/usr/bin/env python3
"""Detect file changes outside the selected Project Intelligence scope."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import runpy
from pathlib import Path


VCS_DIRECTORIES = {".git", ".hg", ".svn"}
SCOPES = ("project", "backend", "frontend")


def is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def raise_walk_error(error: OSError) -> None:
    raise error


def protected_records(notes: Path) -> dict[str, str]:
    """Track human records inside the otherwise writable project subtree."""
    records: dict[str, str] = {}
    overrides = notes / "overrides"
    for directory in (overrides, notes / "onboarding"):
        if directory.is_symlink() or directory.resolve() != directory:
            raise ValueError(f"Redirected project notes directory: {directory}")
    paths = [notes / "onboarding" / "CERTIFICATION.md"]
    if overrides.exists():
        for current, directories, files in os.walk(overrides, onerror=raise_walk_error):
            for name in directories:
                directory = Path(current) / name
                if directory.is_symlink() or directory.resolve() != directory:
                    raise ValueError(f"Redirected override directory: {directory}")
            paths.extend(Path(current) / name for name in files)
    for path in paths:
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f"Expected a regular protected file: {path}")
        if path.is_file():
            records[path.relative_to(notes).as_posix()] = file_hash(path)
    return records


def placeholder_hashes() -> dict[str, str]:
    # Load the initializer's exact UTF-8/LF templates without creating __pycache__ in the app.
    templates = runpy.run_path(str(Path(__file__).with_name("initialize_project_intelligence.py")))
    certification = "onboarding/CERTIFICATION.md"
    defaults = {**templates["OVERRIDE_FILES"], certification: templates["GENERATED_FILES"][certification]}
    return {name: hashlib.sha256(body.encode("utf-8")).hexdigest() for name, body in defaults.items()}


def inventory(project_root: Path, allowed_root: Path) -> dict[str, dict[str, str | int]]:
    result: dict[str, dict[str, str | int]] = {}
    for current, directories, files in os.walk(project_root, followlinks=False, onerror=raise_walk_error):
        current_path = Path(current)
        traversable: list[str] = []
        for name in sorted(directories):
            path = current_path / name
            relative = path.relative_to(project_root).as_posix()
            if name in VCS_DIRECTORIES or path == allowed_root:
                continue
            if path.is_symlink():
                result[relative] = {"kind": "symlink", "target": os.readlink(path)}
                continue
            traversable.append(name)
        directories[:] = traversable
        for name in sorted(files):
            path = current_path / name
            relative = path.relative_to(project_root).as_posix()
            if path.is_symlink():
                result[relative] = {"kind": "symlink", "target": os.readlink(path)}
            elif path.is_file():
                stat = path.stat()
                result[relative] = {
                    "kind": "file",
                    "size": stat.st_size,
                    "sha256": file_hash(path),
                }
    return result


def runtime_paths(project_root: Path, signals_root: Path, scope: str = "project") -> tuple[Path, Path]:
    if not project_root.is_dir():
        raise ValueError(f"Application root does not exist: {project_root}")
    if not signals_root.is_dir():
        raise ValueError(f"Signals runtime root does not exist: {signals_root}")
    if not is_relative_to(signals_root, project_root):
        raise ValueError("Signals runtime root must be within the application root")
    if scope not in SCOPES:
        raise ValueError("Unsupported onboarding scope")
    allowed_root = signals_root / ".signals" / "project"
    if scope != "project":
        allowed_root = allowed_root / scope
    for path in (allowed_root, *allowed_root.parents):
        if path == signals_root:
            break
        if path.is_symlink() or path.resolve() != path or (path.exists() and not path.is_dir()):
            raise ValueError(f"Expected a regular directory for Project Intelligence: {path}")
    return project_root, allowed_root


def write_snapshot(args: argparse.Namespace) -> int:
    project_root = args.project_root.expanduser().resolve()
    signals_root = args.signals_root.expanduser().resolve()
    output = args.output.expanduser().resolve()
    project_root, allowed_root = runtime_paths(project_root, signals_root, args.scope)
    if is_relative_to(output, project_root):
        raise ValueError("Snapshot output must be outside the application root")
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "scope": args.scope,
        "project_root": str(project_root),
        "signals_root": str(signals_root),
        "allowed_root": str(allowed_root),
        "files": inventory(project_root, allowed_root),
    }
    if args.scope == "project":
        payload["protected"] = protected_records(allowed_root)
        payload["placeholders"] = placeholder_hashes()
    with output.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(f"Application guard snapshot: {output}")
    print(f"Protected entries: {len(payload['files'])}")
    return 0


def verify_snapshot(args: argparse.Namespace) -> int:
    snapshot = args.snapshot.expanduser().resolve()
    payload = json.loads(snapshot.read_text(encoding="utf-8"))
    if payload.get("version") != 1:
        raise ValueError("Unsupported application guard snapshot version")
    project_root = Path(payload["project_root"]).resolve()
    signals_root = Path(payload["signals_root"]).resolve()
    project_root, allowed_root = runtime_paths(project_root, signals_root, payload.get("scope", "project"))
    if Path(payload["allowed_root"]).resolve() != allowed_root:
        raise ValueError("Snapshot allowed root does not match the current runtime root")

    before = payload["files"]
    after = inventory(project_root, allowed_root)
    full_scope = payload.get("scope", "project") == "project"
    if full_scope:
        if "protected" in payload:
            prefix = allowed_root.relative_to(project_root).as_posix()
            original = payload["protected"]
            for name, digest in original.items():
                before[f"{prefix}/{name}"] = digest
            for name, digest in protected_records(allowed_root).items():
                if name not in original and payload["placeholders"].get(name) == digest:
                    continue
                after[f"{prefix}/{name}"] = digest
        else:
            print("Legacy snapshot: human records were not captured. Verify them separately.")
    added = sorted(after.keys() - before.keys())
    deleted = sorted(before.keys() - after.keys())
    modified = sorted(path for path in before.keys() & after.keys() if before[path] != after[path])

    if not (added or deleted or modified):
        status = "LIMITED" if full_scope and "protected" not in payload else "PASS"
        print(f"Application read-only guard: {status}")
        print(f"Changes outside {allowed_root.relative_to(signals_root).as_posix()}: 0")
        return 0

    print("Application read-only guard: FAIL")
    for label, paths in (("ADDED", added), ("DELETED", deleted), ("MODIFIED", modified)):
        for path in paths:
            print(f"{label}: {path}")
    return 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    snapshot = subparsers.add_parser("snapshot")
    snapshot.add_argument("--project-root", required=True, type=Path)
    snapshot.add_argument("--signals-root", required=True, type=Path)
    snapshot.add_argument("--output", required=True, type=Path)
    snapshot.add_argument("--scope", choices=SCOPES, default="project")
    snapshot.set_defaults(handler=write_snapshot)

    verify = subparsers.add_parser("verify")
    verify.add_argument("--snapshot", required=True, type=Path)
    verify.set_defaults(handler=verify_snapshot)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
