#!/usr/bin/env python3
"""Build the self-contained EMIT Signals Codex developer package."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE = ROOT / "src" / "knowledge"
DIST = ROOT / "dist"
METADATA_FILE = KNOWLEDGE / "metadata" / "build-metadata.json"

DIRECTORY_MAPPINGS = (
    (KNOWLEDGE / "docs" / "frontend", DIST / ".signals" / "docs" / "frontend", "frontend"),
    (KNOWLEDGE / "agent", DIST / ".signals" / "docs" / "agent", "agent"),
    (KNOWLEDGE / "docs" / "signals", DIST / ".signals" / "docs" / "framework", "framework"),
    (KNOWLEDGE / "docs" / "architecture", DIST / ".signals" / "docs" / "architecture", "architecture"),
    (KNOWLEDGE / "patterns", DIST / ".signals" / "docs" / "patterns", "patterns"),
    (KNOWLEDGE / "references", DIST / ".signals" / "docs" / "references", "references"),
    (KNOWLEDGE / "examples", DIST / ".signals" / "examples", "examples"),
    (KNOWLEDGE / "templates", DIST / ".signals" / "templates", "templates"),
)

TOP_LEVEL_FILES = (
    (KNOWLEDGE / "AGENTS.md", DIST / "AGENTS.md", "agents-entry"),
    (KNOWLEDGE / "package" / "README.md", DIST / "README.md", "package"),
    (KNOWLEDGE / "package" / "PROMPT-EXAMPLES.md", DIST / "PROMPT-EXAMPLES.md", "package"),
    (KNOWLEDGE / "package" / "MANIFEST.md", DIST / "MANIFEST.md", "package"),
    (KNOWLEDGE / "package" / "VERSION", DIST / "VERSION", "package"),
    (KNOWLEDGE / "metadata" / "SOURCES.md", DIST / ".signals" / "metadata" / "SOURCES.md", "metadata"),
)

REWRITES: dict[str, tuple[tuple[str, str, str], ...]] = {
    "agents-entry": (
        ("docs/frontend/", ".signals/docs/frontend/", "AGENTS frontend paths"),
        ("docs/signals/", ".signals/docs/framework/", "AGENTS framework paths"),
        ("docs/architecture/", ".signals/docs/architecture/", "AGENTS architecture paths"),
        ("agent/", ".signals/docs/agent/", "AGENTS agent paths"),
        ("patterns/", ".signals/docs/patterns/", "AGENTS pattern paths"),
        ("skills/", ".agents/skills/", "AGENTS skill paths"),
        ("references/", ".signals/docs/references/", "AGENTS reference paths"),
    ),
    "agent": (
        ("../docs/frontend/", "../frontend/", "agent frontend links"),
        ("../docs/signals/", "../framework/", "agent framework links"),
        ("../docs/architecture/", "../architecture/", "agent architecture links"),
        ("../skills/", "../../../.agents/skills/", "agent skill links"),
    ),
    "architecture": (
        ("../signals/", "../framework/", "architecture framework links"),
        ("../../patterns/", "../patterns/", "architecture pattern links"),
        ("../../references/", "../references/", "architecture reference links"),
        ("../../agent/", "../agent/", "architecture agent links"),
    ),
    "framework": (
        ("../../patterns/", "../patterns/", "framework pattern links"),
        ("../../skills/", "../../../.agents/skills/", "framework skill links"),
    ),
    "patterns": (
        ("../docs/signals/", "../framework/", "pattern framework links"),
        ("../docs/architecture/", "../architecture/", "pattern architecture links"),
        ("../skills/", "../../../.agents/skills/", "pattern skill links"),
    ),
    "references": (
        ("../examples/", "../../examples/", "reference example links"),
        ("../docs/architecture/", "../architecture/", "reference architecture links"),
    ),
    "examples": (
        ("../docs/signals/", "../docs/framework/", "example framework links"),
        ("../patterns/", "../docs/patterns/", "example pattern links"),
        ("../skills/", "../../.agents/skills/", "example skill links"),
    ),
    "skills": (
        ("../../docs/frontend/", "../../../.signals/docs/frontend/", "Skill frontend links"),
        ("../../AGENTS.md", "../../../AGENTS.md", "Skill AGENTS links"),
        ("../../agent/", "../../../.signals/docs/agent/", "Skill agent links"),
        ("../../docs/signals/", "../../../.signals/docs/framework/", "Skill framework links"),
        ("../../docs/architecture/", "../../../.signals/docs/architecture/", "Skill architecture links"),
        ("../../patterns/", "../../../.signals/docs/patterns/", "Skill pattern links"),
        ("../../references/", "../../../.signals/docs/references/", "Skill reference links"),
        ("../../metadata/", "../../../.signals/metadata/", "Skill metadata links"),
        ("../../templates/", "../../../.signals/templates/", "Skill template links"),
    ),
    "package": (
        ("../docs/frontend/", ".signals/docs/frontend/", "package frontend links"),
        ("../templates/", ".signals/templates/", "README template links"),
        ("../metadata/", ".signals/metadata/", "README metadata links"),
        ("../skills/", ".agents/skills/", "README skill links"),
        (".signals/metadata/build-metadata.json", ".signals/metadata/VERSION.md", "README generated-version links"),
    ),
}


def load_metadata() -> dict[str, str]:
    metadata = json.loads(METADATA_FILE.read_text(encoding="utf-8"))
    required = {
        "knowledge_version",
        "signals_framework_version",
        "dotnet_target",
        "signals_source_commit",
        "signals_wiki_commit",
        "signals_boilerplate_commit",
        "knowledge_build_date",
    }
    missing = sorted(required - metadata.keys())
    if missing:
        raise ValueError(f"Missing build metadata: {', '.join(missing)}")
    version = (KNOWLEDGE / "package" / "VERSION").read_text(encoding="utf-8").strip()
    if version != metadata["knowledge_version"]:
        raise ValueError("package/VERSION and build-metadata.json disagree")
    return metadata


def rewrite_external_links(text: str, metadata: dict[str, str], counts: Counter[str]) -> str:
    repositories = {
        "Signals": ("Signals", metadata["signals_source_commit"]),
        "Signals-Boilerplate": ("Signals-Boilerplate", metadata["signals_boilerplate_commit"]),
    }

    for source_name, (repository, commit) in repositories.items():
        pattern = re.compile(
            rf"<(?:(?:\.\./)+)(?:upstream/)?{re.escape(source_name)}/(?P<path>[^>]+)>"
        )

        def replace_source(match: re.Match[str]) -> str:
            counts[f"externalized {source_name} source links"] += 1
            path = quote(match.group("path"), safe="/._-")
            return f"<https://github.com/EmitKnowledge/{repository}/blob/{commit}/{path}>"

        text = pattern.sub(replace_source, text)

    wiki_pattern = re.compile(
        r"(?:(?:\.\./)+)(?:upstream/)?Signals-Wiki/(?P<path>[^) >]+\.md)"
    )

    def replace_wiki(match: re.Match[str]) -> str:
        counts["externalized Signals Wiki links"] += 1
        page = match.group("path")[:-3]
        return f"https://github.com/EmitKnowledge/Signals/wiki/{quote(page, safe='/._-')}"

    return wiki_pattern.sub(replace_wiki, text)


def rewrite_text(text: str, category: str, metadata: dict[str, str], counts: Counter[str]) -> str:
    text = rewrite_external_links(text, metadata, counts)
    for old, new, label in REWRITES.get(category, ()):
        occurrences = text.count(old)
        if occurrences:
            text = text.replace(old, new)
            counts[label] += occurrences

    global_rewrites = (
        ("`docs/signals/`", "`.signals/docs/framework/`", "runtime directory labels"),
        ("`docs/signals`", "`.signals/docs/framework`", "runtime directory labels"),
        ("`docs/architecture/`", "`.signals/docs/architecture/`", "runtime directory labels"),
        ("`docs/architecture`", "`.signals/docs/architecture`", "runtime directory labels"),
    )
    for old, new, label in global_rewrites:
        occurrences = text.count(old)
        if occurrences:
            text = text.replace(old, new)
            counts[label] += occurrences
    return text


def write_transformed(source: Path, target: Path, category: str, metadata: dict[str, str], counts: Counter[str]) -> None:
    if not source.is_file():
        raise FileNotFoundError(source)
    text = source.read_text(encoding="utf-8-sig")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(rewrite_text(text, category, metadata, counts), encoding="utf-8")


def copy_markdown_tree(source: Path, target: Path, category: str, metadata: dict[str, str], counts: Counter[str]) -> None:
    if not source.is_dir():
        raise FileNotFoundError(source)
    for path in sorted(source.rglob("*.md")):
        write_transformed(path, target / path.relative_to(source), category, metadata, counts)


def copy_skills(metadata: dict[str, str], counts: Counter[str]) -> None:
    source = KNOWLEDGE / "skills"
    target = DIST / ".agents" / "skills"
    for skill_dir in sorted(path for path in source.iterdir() if path.is_dir()):
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            raise FileNotFoundError(f"Skill has no SKILL.md: {skill_dir}")
        write_transformed(skill_file, target / skill_dir.name / "SKILL.md", "skills", metadata, counts)
        for resource_name in ("agents", "scripts", "references", "examples", "assets"):
            resource_root = skill_dir / resource_name
            if not resource_root.is_dir():
                continue
            for resource in sorted(path for path in resource_root.rglob("*") if path.is_file()):
                if resource.name in {".DS_Store", "Thumbs.db"}:
                    continue
                destination = target / skill_dir.name / resource.relative_to(skill_dir)
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(resource, destination)


def write_version_metadata(metadata: dict[str, str]) -> None:
    target = DIST / ".signals" / "metadata" / "VERSION.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    text = f"""# Signals Agent Knowledge Version

- Signals Agent Knowledge Version: `{metadata['knowledge_version']}`
- Signals framework version: `{metadata['signals_framework_version']}`
- .NET target: `{metadata['dotnet_target']}`
- Signals source commit: `{metadata['signals_source_commit']}`
- Signals Wiki commit: `{metadata['signals_wiki_commit']}`
- Signals Boilerplate commit: `{metadata['signals_boilerplate_commit']}`
- Knowledge build date: `{metadata['knowledge_build_date']}`
"""
    target.write_text(text, encoding="utf-8")


def main() -> int:
    metadata = load_metadata()
    counts: Counter[str] = Counter()

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    for source, target, category in TOP_LEVEL_FILES:
        write_transformed(source, target, category, metadata, counts)
    for source, target, category in DIRECTORY_MAPPINGS:
        copy_markdown_tree(source, target, category, metadata, counts)
    copy_skills(metadata, counts)
    write_version_metadata(metadata)

    print(f"Built {DIST}")
    print(f"Packaged files: {sum(1 for path in DIST.rglob('*') if path.is_file())}")
    print(f"References rewritten: {sum(counts.values())}")
    for label, count in sorted(counts.items()):
        print(f"  {label}: {count}")

    validator = ROOT / "scripts" / "validate-dist.py"
    subprocess.run(
        [sys.executable, str(validator), "--root", str(DIST), "--self-containment"],
        check=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
