#!/usr/bin/env python3
"""Validate the deployable EMIT Signals Codex developer package."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote


REQUIRED_PATHS = (
    "AGENTS.md",
    "README.md",
    "PROMPT-EXAMPLES.md",
    "VERSION",
    "MANIFEST.md",
    ".agents/skills",
    ".signals/docs",
    ".signals/docs/frontend/workflow.md",
    ".signals/docs/frontend/guardrails.md",
    ".signals/docs/frontend/api-consumption.md",
    ".signals/docs/frontend/ui-design.md",
    ".signals/docs/frontend/ui-consistency.md",
    ".signals/docs/frontend/verification.md",
    ".signals/docs/frontend/anti-patterns.md",
    ".signals/docs/frontend/component-architecture.md",
    ".signals/docs/frontend/state-management.md",
    ".signals/docs/frontend/performance.md",
    ".signals/docs/frontend/frameworks/nuxt-2-vue-2.md",
    ".signals/examples",
    ".signals/templates",
    ".signals/metadata/SOURCES.md",
    ".signals/metadata/VERSION.md",
    ".agents/skills/signals-frontend-api-consumption/SKILL.md",
    ".agents/skills/signals-frontend-api-consumption/agents/openai.yaml",
    ".agents/skills/signals-frontend-api-consumption/references/client-selection.md",
    ".agents/skills/signals-frontend-api-consumption/references/outcomes-and-tests.md",
    ".agents/skills/signals-frontend-implement-feature/SKILL.md",
    ".agents/skills/signals-frontend-implement-feature/agents/openai.yaml",
    ".agents/skills/signals-frontend-implement-feature/references/lifecycle-and-regressions.md",
    ".agents/skills/signals-frontend-implement-feature/references/release-compatibility.md",
    ".agents/skills/signals-frontend-solution-design/SKILL.md",
    ".agents/skills/signals-frontend-solution-design/agents/openai.yaml",
    ".agents/skills/signals-frontend-solution-design/references/boundary-decisions.md",
    ".agents/skills/signals-frontend-solution-design/references/design-handoff.md",
    ".agents/skills/signals-frontend-ui-design/SKILL.md",
    ".agents/skills/signals-frontend-ui-design/agents/openai.yaml",
    ".agents/skills/signals-frontend-ui-design/references/interactions.md",
    ".agents/skills/signals-frontend-ui-design/references/data-intensive-interfaces.md",
    ".agents/skills/signals-frontend-ui-design/references/complex-user-journeys.md",
    ".agents/skills/signals-frontend-ui-design/references/layout-and-visual-hierarchy.md",
    ".agents/skills/signals-frontend-ui-design/references/design-handoff.md",
    ".agents/skills/signals-frontend-verification/SKILL.md",
    ".agents/skills/signals-frontend-verification/agents/openai.yaml",
    ".agents/skills/signals-frontend-verification/references/scenarios.md",
    ".agents/skills/signals-frontend-code-review/SKILL.md",
    ".agents/skills/signals-frontend-code-review/agents/openai.yaml",
    ".agents/skills/signals-frontend-code-review/references/review-scenarios.md",
    ".agents/skills/signals-frontend-code-review/references/review-checklist.md",
    ".agents/skills/signals-frontend-code-review/references/review-output-contract.md",
    ".agents/skills/signals-backend-onboarding/SKILL.md",
    ".agents/skills/signals-backend-onboarding/agents/openai.yaml",
    ".agents/skills/signals-backend-onboarding/references/backend-intelligence-contract.md",
    ".agents/skills/signals-frontend-onboarding/SKILL.md",
    ".agents/skills/signals-frontend-onboarding/agents/openai.yaml",
    ".agents/skills/signals-frontend-onboarding/references/frontend-intelligence-contract.md",
    ".agents/skills/signals-project-onboarding/SKILL.md",
    ".agents/skills/signals-project-onboarding/references/project-intelligence-contract.md",
    ".agents/skills/signals-project-onboarding/references/evidence-freshness.md",
    ".agents/skills/signals-project-onboarding/scripts/application_tree_guard.py",
    ".agents/skills/signals-project-onboarding/scripts/initialize_project_intelligence.py",
    ".agents/skills/signals-bootstrap-project/scripts/bootstrap_from_boilerplate.py",
    ".agents/skills/signals-external-integration/SKILL.md",
    ".agents/skills/signals-external-integration/references/architecture.md",
    ".agents/skills/signals-external-integration/references/integration-checklist.md",
    ".agents/skills/signals-external-integration/examples/basic-outbound-integration.md",
    ".agents/skills/signals-external-integration/examples/exposed-integration.md",
    ".agents/skills/signals-external-integration/examples/inbound-webhook-integration.md",
    ".agents/skills/signals-external-integration/examples/distributed-integration.md",
    ".agents/skills/signals-solution-design/SKILL.md",
    ".agents/skills/signals-solution-design/agents/openai.yaml",
    ".agents/skills/signals-solution-design/references/solution-design-template.md",
    ".agents/skills/signals-requirement-analysis-and-clarification/SKILL.md",
    ".agents/skills/signals-requirement-analysis-and-clarification/agents/openai.yaml",
    ".agents/skills/signals-requirement-analysis-and-clarification/references/repository-investigation.md",
    ".agents/skills/signals-requirement-analysis-and-clarification/references/domain-risk-checks.md",
    ".agents/skills/signals-requirement-analysis-and-clarification/references/clarification-and-output.md",
)

EXPECTED_SKILLS = {
    "signals-frontend-api-consumption",
    "signals-frontend-implement-feature",
    "signals-frontend-solution-design",
    "signals-frontend-ui-design",
    "signals-frontend-verification",
    "signals-frontend-code-review",
    "signals-backend-onboarding",
    "signals-frontend-onboarding",
    "signals-project-onboarding",
    "signals-bootstrap-project",
    "signals-implement-feature",
    "signals-business-process",
    "signals-api-process",
    "signals-validation",
    "signals-authorization",
    "signals-data-access",
    "signals-external-integration",
    "signals-distributed-process",
    "signals-recurring-process",
    "signals-testing",
    "signals-code-review",
    "signals-solution-design",
    "signals-requirement-analysis-and-clarification",
}

FORBIDDEN_REFERENCES = (
    "Signals-Codex-Workspace",
    "Signals-Agent-Knowledge",
    "Production-Projects/",
    "Signals-Wiki/",
    "Signals-Boilerplate/",
    "src/knowledge/",
    "src/upstream/",
    "src/production/",
    "src/evaluation/",
)

LEAKAGE_MARKERS = (
    "expected benchmark answer",
    "expected benchmark solution",
    "golden benchmark answer",
    "evaluation solution material",
)

MARKDOWN_LINK = re.compile(r"!?\[[^\]\n]*\]\((?P<target><[^>]+>|[^)\n]+)\)")
CODE_SPAN = re.compile(r"`(?P<value>[^`\n]+)`")
EXTERNAL_URL = re.compile(r"https?://[^\s)>]+")
ABSOLUTE_PATH = re.compile(r"(?:^|[\s(<\"'])(?P<path>/Users/|/home/|[A-Za-z]:\\)", re.MULTILINE)
LIKELY_SECRET = re.compile(
    r"(?i)(?:password|pwd|client[_-]?secret|api[_-]?key)\s*[:=]\s*[\"'][^\"'\n]{8,}[\"']"
)
TEXT_SUFFIXES = {".md", ".py", ".yaml", ".yml", ".json", ".txt"}
SKILL_ALLOWED_ENTRIES = {"SKILL.md", "agents", "scripts", "references", "examples", "assets"}
SKILL_UI_REQUIRED_FIELDS = {"display_name", "short_description", "default_prompt"}
SKILL_UI_OPTIONAL_FIELDS = {"icon_small", "icon_large", "brand_color"}
SKILL_AUXILIARY_DOCS = {"README.md", "INSTALLATION_GUIDE.md", "QUICK_REFERENCE.md", "CHANGELOG.md"}
MAX_SKILL_LINES = 500


@dataclass
class Audit:
    markdown_links: int = 0
    local_references: int = 0
    broken_references: list[str] = field(default_factory=list)
    external_references: int = 0
    workspace_references: list[str] = field(default_factory=list)
    absolute_references: list[str] = field(default_factory=list)
    missing_skill_dependencies: list[str] = field(default_factory=list)
    missing_pattern_references: list[str] = field(default_factory=list)
    evaluation_leakage: list[str] = field(default_factory=list)
    likely_secrets: list[str] = field(default_factory=list)
    structural_errors: list[str] = field(default_factory=list)

    @property
    def errors(self) -> list[str]:
        return (
            self.structural_errors
            + self.broken_references
            + self.workspace_references
            + self.absolute_references
            + self.missing_skill_dependencies
            + self.missing_pattern_references
            + self.evaluation_leakage
            + self.likely_secrets
        )


def markdown_files(root: Path) -> list[Path]:
    return sorted(path for path in root.rglob("*.md") if path.is_file())


def text_files(root: Path) -> list[Path]:
    return sorted(
        path
        for path in root.rglob("*")
        if path.is_file() and (path.suffix.lower() in TEXT_SUFFIXES or path.name == "VERSION")
    )


def normalize_target(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1].strip()
    else:
        target = re.sub(r"\s+(?:\"[^\"]*\"|'[^']*')$", "", target).strip()
    return unquote(target)


def github_slug(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^\w\- ]", "", value)
    value = re.sub(r"\s+", "-", value)
    return re.sub(r"-+", "-", value).strip("-")


def anchors(path: Path) -> set[str]:
    result: set[str] = set()
    in_fence = False
    seen: dict[str, int] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue
        base = github_slug(match.group(1))
        number = seen.get(base, 0)
        seen[base] = number + 1
        result.add(base if number == 0 else f"{base}-{number}")
    return result


def local_target(root: Path, source: Path, target: str) -> tuple[Path, str]:
    path_text, _, fragment = target.partition("#")
    candidate = source if not path_text else source.parent / path_text
    return candidate.resolve(), github_slug(fragment) if fragment else ""


def check_local_reference(root: Path, source: Path, target: str, audit: Audit, context: str) -> None:
    resolved, fragment = local_target(root, source, target)
    audit.local_references += 1
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        message = f"{source.relative_to(root)}: path escapes package: {target}"
        audit.broken_references.append(message)
        if ".agents/skills/" in source.as_posix():
            audit.missing_skill_dependencies.append(message)
        return
    if not resolved.exists():
        message = f"{source.relative_to(root)}: missing {context}: {target}"
        audit.broken_references.append(message)
        if ".agents/skills/" in source.as_posix():
            audit.missing_skill_dependencies.append(message)
        if "patterns/" in target:
            audit.missing_pattern_references.append(message)
        return
    if fragment:
        if not resolved.is_file() or resolved.suffix.lower() != ".md" or fragment not in anchors(resolved):
            audit.broken_references.append(
                f"{source.relative_to(root)}: missing anchor #{fragment} in {target.partition('#')[0] or source.name}"
            )


def strip_external_urls(text: str) -> str:
    return EXTERNAL_URL.sub("", text)


def parse_quoted_yaml_string(raw_value: str) -> str | None:
    value = raw_value.strip()
    if not (value.startswith('"') and value.endswith('"')):
        return None
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, str) else None


def validate_skill_ui(skill_dir: Path, audit: Audit) -> None:
    metadata_file = skill_dir / "agents" / "openai.yaml"
    if not metadata_file.is_file():
        audit.structural_errors.append(f"Skill is missing agents/openai.yaml: {skill_dir.name}")
        return

    text = metadata_file.read_text(encoding="utf-8")
    if "\t" in text:
        audit.structural_errors.append(f"Skill UI metadata contains tab indentation: {skill_dir.name}")
    if not re.search(r"(?m)^interface:\s*$", text):
        audit.structural_errors.append(f"Skill UI metadata is missing interface: {skill_dir.name}")

    interface_fields: dict[str, str] = {}
    for match in re.finditer(r"(?m)^  (?P<key>[a-z_]+):\s*(?P<value>.+?)\s*$", text):
        key = match.group("key")
        if key not in SKILL_UI_REQUIRED_FIELDS | SKILL_UI_OPTIONAL_FIELDS:
            continue
        parsed = parse_quoted_yaml_string(match.group("value"))
        if parsed is None:
            audit.structural_errors.append(
                f"Skill UI metadata value must be a quoted string: {skill_dir.name}:{key}"
            )
            continue
        interface_fields[key] = parsed

    missing = SKILL_UI_REQUIRED_FIELDS - set(interface_fields)
    if missing:
        audit.structural_errors.append(
            f"Skill UI metadata is missing {', '.join(sorted(missing))}: {skill_dir.name}"
        )
        return

    if not interface_fields["display_name"].strip():
        audit.structural_errors.append(f"Skill display_name is empty: {skill_dir.name}")
    short_description = interface_fields["short_description"]
    if not 25 <= len(short_description) <= 64:
        audit.structural_errors.append(
            f"Skill short_description must be 25-64 characters: {skill_dir.name}"
        )
    if f"${skill_dir.name}" not in interface_fields["default_prompt"]:
        audit.structural_errors.append(
            f"Skill default_prompt must mention ${skill_dir.name}: {skill_dir.name}"
        )

    for icon_field in ("icon_small", "icon_large"):
        icon_path = interface_fields.get(icon_field)
        if not icon_path:
            continue
        if not icon_path.startswith("./assets/") or not (skill_dir / icon_path[2:]).is_file():
            audit.structural_errors.append(
                f"Skill {icon_field} must reference an existing ./assets file: {skill_dir.name}"
            )


def validate_skill_resources(skill_dir: Path, skill_content: str, audit: Audit) -> None:
    for entry in sorted(skill_dir.iterdir()):
        if entry.name not in SKILL_ALLOWED_ENTRIES:
            audit.structural_errors.append(
                f"Skill contains an unsupported top-level entry: {skill_dir.name}/{entry.name}"
            )

    for auxiliary_name in sorted(SKILL_AUXILIARY_DOCS):
        if (skill_dir / auxiliary_name).exists():
            audit.structural_errors.append(
                f"Skill contains extraneous auxiliary documentation: {skill_dir.name}/{auxiliary_name}"
            )

    for resource_dir_name in ("scripts", "references", "examples"):
        resource_dir = skill_dir / resource_dir_name
        if not resource_dir.is_dir():
            continue
        for resource in sorted(path for path in resource_dir.rglob("*") if path.is_file()):
            relative = resource.relative_to(skill_dir).as_posix()
            if relative not in skill_content:
                audit.structural_errors.append(
                    f"Skill resource is not linked directly from SKILL.md: {skill_dir.name}/{relative}"
                )
            if resource_dir_name == "references" and resource.suffix.lower() == ".md":
                lines = resource.read_text(encoding="utf-8").splitlines()
                if len(lines) > 100:
                    opening = "\n".join(lines[:30]).lower()
                    if "## contents" not in opening and "## table of contents" not in opening:
                        audit.structural_errors.append(
                            f"Long Skill reference is missing an opening contents section: "
                            f"{skill_dir.name}/{relative}"
                        )


def validate_structure(root: Path, audit: Audit) -> None:
    for relative in REQUIRED_PATHS:
        if not (root / relative).exists():
            audit.structural_errors.append(f"Required path is missing: {relative}")

    skills_root = root / ".agents" / "skills"
    if not skills_root.is_dir():
        return
    actual = {path.name for path in skills_root.iterdir() if path.is_dir()}
    for missing in sorted(EXPECTED_SKILLS - actual):
        audit.structural_errors.append(f"Required Skill is missing: {missing}")
    for skill_dir in sorted(path for path in skills_root.iterdir() if path.is_dir()):
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file() or not skill_file.read_text(encoding="utf-8").strip():
            audit.structural_errors.append(f"Skill is empty or missing SKILL.md: {skill_dir.name}")
            continue
        content = skill_file.read_text(encoding="utf-8")
        if len(content.splitlines()) >= MAX_SKILL_LINES:
            audit.structural_errors.append(
                f"Skill must remain under {MAX_SKILL_LINES} lines: {skill_dir.name}"
            )
        frontmatter_match = re.match(r"^---\n(?P<body>.*?)\n---(?:\n|$)", content, flags=re.DOTALL)
        if not frontmatter_match:
            audit.structural_errors.append(f"Skill has invalid YAML frontmatter delimiters: {skill_dir.name}")
            continue
        fields: dict[str, str] = {}
        invalid_lines: list[str] = []
        for line in frontmatter_match.group("body").splitlines():
            if not line.strip():
                continue
            field_match = re.match(r"^(?P<key>[a-z-]+):\s*(?P<value>.+?)\s*$", line)
            if not field_match:
                invalid_lines.append(line)
                continue
            fields[field_match.group("key")] = field_match.group("value").strip("\"'")
        if invalid_lines or set(fields) != {"name", "description"}:
            audit.structural_errors.append(f"Skill frontmatter must contain only name and description: {skill_dir.name}")
            continue
        if fields["name"] != skill_dir.name or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", fields["name"]):
            audit.structural_errors.append(f"Skill name does not match its folder or naming rules: {skill_dir.name}")
        description = fields["description"].strip()
        if not description or len(description) > 1024 or "TODO" in description or "<" in description or ">" in description:
            audit.structural_errors.append(f"Skill description is missing or invalid: {skill_dir.name}")
        if not re.search(r"\buse\b|\bwhen\b", description, flags=re.IGNORECASE):
            audit.structural_errors.append(
                f"Skill description must explain when to use the Skill: {skill_dir.name}"
            )
        if "TODO" in content:
            audit.structural_errors.append(f"Skill contains an unresolved TODO: {skill_dir.name}")
        validate_skill_ui(skill_dir, audit)
        validate_skill_resources(skill_dir, content, audit)

    for path in root.rglob("*"):
        if path.is_symlink():
            audit.structural_errors.append(f"Symlinks are not allowed in the package: {path.relative_to(root)}")
        elif path.is_file() and path.suffix.lower() == ".md" and not path.read_text(encoding="utf-8-sig").strip():
            audit.structural_errors.append(f"Empty Markdown document: {path.relative_to(root)}")
        lowered_parts = {part.lower() for part in path.relative_to(root).parts}
        if lowered_parts.intersection({"evaluation", "analysis", "pattern-candidates"}):
            audit.evaluation_leakage.append(f"Internal-only path packaged: {path.relative_to(root)}")


def validate_references(root: Path, audit: Audit) -> None:
    for path in text_files(root):
        text = path.read_text(encoding="utf-8")
        without_urls = strip_external_urls(text)

        for forbidden in FORBIDDEN_REFERENCES:
            if forbidden in without_urls:
                audit.workspace_references.append(f"{path.relative_to(root)}: contains {forbidden}")
        for match in ABSOLUTE_PATH.finditer(without_urls):
            audit.absolute_references.append(
                f"{path.relative_to(root)}: contains absolute path prefix {match.group('path')}"
            )
        if LIKELY_SECRET.search(without_urls):
            audit.likely_secrets.append(f"{path.relative_to(root)}: contains a likely hardcoded secret")
        lowered = without_urls.lower()
        for marker in LEAKAGE_MARKERS:
            if marker in lowered:
                audit.evaluation_leakage.append(f"{path.relative_to(root)}: contains leakage marker {marker}")

        if path.suffix.lower() != ".md":
            continue

        markdown_targets: set[str] = set()
        for match in MARKDOWN_LINK.finditer(text):
            audit.markdown_links += 1
            target = normalize_target(match.group("target"))
            markdown_targets.add(target)
            if target.startswith(("http://", "https://", "mailto:")):
                audit.external_references += 1
                continue
            check_local_reference(root, path, target, audit, "Markdown target")

        if path == root / "AGENTS.md" or ".agents/skills/" in path.as_posix():
            for match in CODE_SPAN.finditer(text):
                value = match.group("value").strip().rstrip(".,;:")
                if not value.startswith((".signals/", ".agents/")):
                    continue
                if value in markdown_targets or any(target.endswith(value) for target in markdown_targets):
                    continue
                check_local_reference(root, path, value, audit, "local path")


def validate_package(root: Path) -> Audit:
    audit = Audit()
    if not root.is_dir():
        audit.structural_errors.append(f"Distribution root does not exist: {root}")
        return audit
    # Reject local knowledge before scanning text or copying the distribution for isolation.
    signals = root / ".signals"
    if signals.is_dir() and any(child.name.casefold() == "project" for child in signals.iterdir()):
        audit.structural_errors.append("Application-specific knowledge is not distributable: .signals/project")
        return audit
    validate_structure(root, audit)
    validate_references(root, audit)
    return audit


def print_report(audit: Audit, self_containment: str) -> None:
    required_pass = not audit.structural_errors
    print("Reference integrity audit")
    print(f"Markdown links checked: {audit.markdown_links}")
    print(f"Local file references checked: {audit.local_references}")
    print(f"Broken references found: {len(audit.broken_references)}")
    print(f"External references found: {audit.external_references}")
    print(f"Workspace-specific references found: {len(audit.workspace_references)}")
    print(f"Absolute filesystem references found: {len(audit.absolute_references)}")
    print(f"Missing Skill dependencies: {len(audit.missing_skill_dependencies)}")
    print(f"Missing pattern references: {len(audit.missing_pattern_references)}")
    print(f"Evaluation leakage: {len(audit.evaluation_leakage)}")
    print(f"Potential hardcoded secrets: {len(audit.likely_secrets)}")
    print()
    print(f"Required files: {'PASS' if required_pass else 'FAIL'}")
    print(f"Broken internal links: {len(audit.broken_references)}")
    print(f"Forbidden runtime references: {len(audit.workspace_references) + len(audit.absolute_references)}")
    print(f"Missing Skill dependencies: {len(audit.missing_skill_dependencies)}")
    print(f"Evaluation leakage: {len(audit.evaluation_leakage)}")
    print(f"Potential hardcoded secrets: {len(audit.likely_secrets)}")
    print(f"Self-containment test: {self_containment}")
    if audit.errors:
        print("\nFailures:")
        for error in dict.fromkeys(audit.errors):
            print(f"- {error}")


def isolated_validation(root: Path) -> Audit:
    with tempfile.TemporaryDirectory(prefix="tmp-dist-validation-") as temp_name:
        temporary_root = Path(temp_name)
        for child in root.iterdir():
            target = temporary_root / child.name
            if child.is_dir():
                shutil.copytree(child, target)
            else:
                shutil.copy2(child, target)
        return validate_package(temporary_root)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1] / "dist")
    parser.add_argument("--self-containment", action="store_true")
    args = parser.parse_args()

    root = args.root.resolve()
    audit = validate_package(root)
    isolated_audit: Audit | None = None
    self_containment = "NOT RUN"
    if args.self_containment and not audit.errors:
        isolated_audit = isolated_validation(root)
        self_containment = "PASS" if not isolated_audit.errors else "FAIL"

    combined_errors = list(audit.errors)
    if isolated_audit is not None:
        combined_errors.extend(isolated_audit.errors)
    print_report(audit, self_containment)
    return 1 if combined_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
