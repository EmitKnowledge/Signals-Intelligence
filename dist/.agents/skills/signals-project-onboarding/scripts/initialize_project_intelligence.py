#!/usr/bin/env python3
"""Create missing Project Intelligence files without overwriting existing knowledge."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path


GENERATED_FILES = {
    "PROJECT.md": """# Project

## Purpose
## Technology
## Project Structure
## Architecture
## Domain
## Important Workflows
## Persistence
## Integrations
## Testing
## Project Conventions
## Signals Differences
## Legacy Considerations
## Human Overrides
## Known Conflicts
## Onboarding Status
""",
    "architecture/OVERVIEW.md": "# Architecture Overview\n",
    "architecture/STRUCTURE.md": "# Project Structure\n",
    "architecture/DEPENDENCIES.md": "# Dependencies\n",
    "architecture/DATA-FLOW.md": "# Data Flow\n",
    "architecture/INTEGRATIONS.md": "# Integrations\n",
    "domain/GLOSSARY.md": "# Domain Glossary\n",
    "domain/ENTITIES.md": "# Domain Entities\n",
    "domain/WORKFLOWS.md": "# Domain Workflows\n",
    "domain/BUSINESS-RULES.md": "# Business Rules\n",
    "domain/INVARIANTS.md": "# Domain Invariants\n",
    "engineering/CONVENTIONS.md": "# Engineering Conventions\n",
    "engineering/PATTERNS.md": "# Engineering Patterns\n",
    "engineering/TESTING.md": "# Testing Approach\n",
    "engineering/TECHNICAL-DEBT.md": "# Technical Debt\n",
    "requirements/FEATURES.md": "# Features\n",
    "requirements/REQUIREMENTS-INDEX.md": "# Requirements Index\n",
    "history/DECISIONS.md": "# Historical Decisions\n",
    "history/KNOWN-PROBLEMS.md": "# Known Problems\n",
    "history/LEGACY-BEHAVIOR.md": "# Legacy Behavior\n",
    "onboarding/STATUS.md": """# Signals Intelligence Project Onboarding

## Status
IN_PROGRESS
""",
    "onboarding/CONFLICTS.md": """# Project Intelligence Conflicts

No conflicts have been analyzed yet.
""",
    "onboarding/CERTIFICATION.md": """# Project Intelligence Certification

Not certified. Certification is performed by a human or a separate certification workflow.
""",
}

OVERRIDE_FILES = {
    "overrides/PROJECT-RULES.md": """# Project Rules

Human-authored project rules belong here. This file is authoritative and onboarding must not overwrite it.
""",
    "overrides/DOMAIN-CORRECTIONS.md": """# Domain Corrections

Human-authored domain corrections belong here. This file is authoritative and onboarding must not overwrite it.
""",
    "overrides/ARCHITECTURE-CORRECTIONS.md": """# Architecture Corrections

Human-authored architecture corrections belong here. This file is authoritative and onboarding must not overwrite it.
""",
}


def yaml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def validate_runtime_root(root: Path) -> None:
    required = (root / "AGENTS.md", root / ".agents", root / ".signals")
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise ValueError(
            "Signals runtime root is missing required installed-package markers: "
            + ", ".join(missing)
        )
    for directory in (root / ".agents", root / ".signals"):
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError(f"Installed-package directory must be a real directory: {directory}")


def create_exclusive(path: Path, content: str, intelligence_root: Path) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not is_relative_to(path.parent.resolve(), intelligence_root.resolve()):
        raise ValueError(f"Refusing to write through a path outside Project Intelligence: {path}")
    try:
        with path.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
    except FileExistsError:
        return False
    return True


def project_yaml(project_root: Path, signals_root: Path) -> str:
    relative_root = Path(os.path.relpath(project_root, signals_root)).as_posix()
    return f"""project:
  name: {yaml_string(project_root.name)}
  description: ""

source:
  root: {yaml_string(relative_root)}

onboarding:
  status: "in_progress"

intelligence:
  generated: false
  reviewed: false
  certified: false

rules:
  inherit_signals_rules: true
  preserve_existing_architecture: true
  require_evidence: true
  detect_conflicts: true

project_overrides:
  path: "overrides"
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--signals-root", required=True, type=Path)
    parser.add_argument("--project-root", required=True, type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    signals_root = args.signals_root.expanduser().resolve()
    project_root = args.project_root.expanduser().resolve()
    if not project_root.is_dir():
        raise ValueError(f"Application root does not exist or is not a directory: {project_root}")
    validate_runtime_root(signals_root)

    intelligence_root = signals_root / ".signals" / "project"
    if intelligence_root.is_symlink():
        raise ValueError(f"Project Intelligence root must not be a symlink: {intelligence_root}")
    intelligence_root.mkdir(parents=True, exist_ok=True)
    (intelligence_root / "tasks").mkdir(parents=True, exist_ok=True)

    files = dict(GENERATED_FILES)
    files["PROJECT.yaml"] = project_yaml(project_root, signals_root)
    files.update(OVERRIDE_FILES)

    created: list[str] = []
    preserved: list[str] = []
    for relative, content in sorted(files.items()):
        destination = intelligence_root / relative
        if create_exclusive(destination, content, intelligence_root):
            created.append(relative)
        else:
            preserved.append(relative)

    print(f"Project Intelligence root: {intelligence_root}")
    print(f"Created missing files: {len(created)}")
    for relative in created:
        print(f"  + {relative}")
    print(f"Preserved existing files: {len(preserved)}")
    for relative in preserved:
        print(f"  = {relative}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
