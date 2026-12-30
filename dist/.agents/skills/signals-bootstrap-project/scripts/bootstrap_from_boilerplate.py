#!/usr/bin/env python3
"""Safely materialize a new Signals application from a local Boilerplate checkout."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import stat
import subprocess
import tempfile
import uuid
from pathlib import Path


IGNORED_PARTS = {".git", ".vs", "bin", "obj", "__pycache__"}
IGNORED_FILES = {".DS_Store", "Thumbs.db"}
PACKAGE_ENTRIES = {
    ".agents",
    ".signals",
    "AGENTS.md",
    "MANIFEST.md",
    "PROMPT-EXAMPLES.md",
    "VERSION",
}
HOST_PATHS = {
    "web": Path("30 Hosts/01 Web"),
    "worker": Path("30 Hosts/02 Worker"),
    "migrator": Path("30 Hosts/03 Migrator"),
}
HOST_LABELS = {
    "web": "01 Web",
    "worker": "02 Worker",
    "migrator": "03 Migrator",
}
TEXT_SUFFIXES = {
    ".app",
    ".bat",
    ".config",
    ".cs",
    ".csproj",
    ".json",
    ".md",
    ".props",
    ".sln",
    ".targets",
    ".txt",
    ".xml",
}
KNOWLEDGE_ONLY_ENTRIES = {
    ".agents",
    ".signals",
    ".git",
    ".gitignore",
    ".DS_Store",
    "AGENTS.md",
    "MANIFEST.md",
    "PROMPT-EXAMPLES.md",
    "README.md",
    "VERSION",
}
REQUIRED_TEMPLATE_PATHS = {
    Path("00 Solution/App.sln"),
    Path("01 Common/App.Common/App.Common.csproj"),
    Path("02 Configuration/App.Configuration/App.Configuration.csproj"),
    Path("03 Resources/App.Resources/App.Resources.csproj"),
    Path("10 Core/01 Domain/App.Core.Domain/App.Core.Domain.csproj"),
    Path("10 Core/02 Contracts/App.Core.Contracts/App.Core.Contracts.csproj"),
    Path("10 Core/03 Processes/App.Core.Processes/App.Core.Processes.csproj"),
    Path("20 Infrastructure/01 Repositories/App.Infrastructure.Repositories/App.Infrastructure.Repositories.csproj"),
    Path("20 Infrastructure/03 Integrations/App.Integrations.Example/App.Integrations.Example.csproj"),
    Path("30 Hosts/01 Web/App.Web/App.Web.csproj"),
    Path("30 Hosts/02 Worker/App.Worker/App.Worker.csproj"),
    Path("30 Hosts/03 Migrator/App.Migrator/App.Migrator.csproj"),
    Path("40 Tests/App.Tests.Integration/App.Tests.Integration.csproj"),
}
OFFICIAL_ORIGINS = {
    "https://github.com/EmitKnowledge/Signals-Boilerplate.git",
    "https://github.com/EmitKnowledge/Signals-Boilerplate",
    "git@github.com:EmitKnowledge/Signals-Boilerplate.git",
}
COMMIT_PATTERN = re.compile(r"Signals Boilerplate commit:\s*`([0-9a-fA-F]{40})`")
NAMESPACE_PATTERN = re.compile(r"^[A-Z][A-Za-z0-9]*(?:\.[A-Z][A-Za-z0-9]*)*$")
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DISPLAY_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._-]{0,99}$")
PROJECT_LINE_PATTERN = re.compile(
    r'^Project\("\{[0-9A-Fa-f-]{36}\}"\)\s*=.*?,\s*"\{(?P<guid>[0-9A-Fa-f-]{36})\}"\s*$',
    re.MULTILINE,
)
SOLUTION_GUID_PATTERN = re.compile(r"SolutionGuid\s*=\s*\{(?P<guid>[0-9A-Fa-f-]{36})\}")


class BootstrapError(RuntimeError):
    pass


def command_output(arguments: list[str], cwd: Path) -> str:
    completed = subprocess.run(
        arguments,
        cwd=str(cwd),
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return completed.stdout.strip()


def expected_commit_from_package(package_root: Path) -> str | None:
    source_metadata = package_root / ".signals" / "metadata" / "SOURCES.md"
    if not source_metadata.is_file():
        return None
    match = COMMIT_PATTERN.search(source_metadata.read_text(encoding="utf-8"))
    return match.group(1).lower() if match else None


def is_knowledge_package(path: Path) -> bool:
    return all(
        candidate.is_file()
        for candidate in (
            path / "AGENTS.md",
            path / ".signals" / "metadata" / "SOURCES.md",
            path / ".agents" / "skills" / "signals-bootstrap-project" / "SKILL.md",
        )
    )


def resolve_knowledge_package(explicit: Path | None, target: Path, target_has_package: bool) -> Path:
    if target_has_package:
        return target
    if explicit:
        package_root = explicit.expanduser().resolve()
        if not is_knowledge_package(package_root):
            raise BootstrapError(f"--knowledge-package is not a deployable Signals package: {package_root}")
        return package_root
    for candidate in Path(__file__).resolve().parents:
        if is_knowledge_package(candidate):
            return candidate
    raise BootstrapError(
        "Cannot locate the deployable Signals knowledge package. Run the script from dist/ or pass "
        "--knowledge-package <dist-directory>."
    )


def validate_arguments(args: argparse.Namespace) -> tuple[Path, Path, str, str, str]:
    source = args.boilerplate.expanduser().resolve()
    target = args.target.expanduser().resolve()
    namespace = args.root_namespace
    display_name = args.display_name or namespace.split(".")[-1]
    slug = args.project_slug or re.sub(r"[^a-z0-9]+", "-", display_name.lower()).strip("-")

    if not NAMESPACE_PATTERN.fullmatch(namespace):
        raise BootstrapError("--root-namespace must use dot-separated PascalCase identifiers")
    if not DISPLAY_PATTERN.fullmatch(display_name):
        raise BootstrapError("--display-name contains unsupported characters or is too long")
    if not SLUG_PATTERN.fullmatch(slug):
        raise BootstrapError("--project-slug must contain lowercase letters/digits separated by hyphens")
    if not source.is_dir():
        raise BootstrapError(f"Boilerplate directory does not exist: {source}")
    if target == Path(target.anchor) or target == Path.home().resolve():
        raise BootstrapError("Refusing to use a filesystem root or home directory as the target")
    if source == target or source in target.parents or target in source.parents:
        raise BootstrapError("Boilerplate and target directories must not contain one another")
    return source, target, namespace, display_name, slug


def validate_template(source: Path, expected_commit: str | None, allow_unverified: bool) -> str:
    missing = sorted(str(path) for path in REQUIRED_TEMPLATE_PATHS if not (source / path).is_file())
    if missing:
        raise BootstrapError("Boilerplate shape is incomplete; missing: " + ", ".join(missing))
    for path in source.rglob("*"):
        if path.is_symlink():
            raise BootstrapError(f"Boilerplate contains a symlink: {path.relative_to(source)}")

    git_dir = source / ".git"
    if not git_dir.exists():
        if expected_commit and not allow_unverified:
            raise BootstrapError(
                "Boilerplate has no Git metadata, so its pinned revision cannot be verified; "
                "provide a Git checkout or explicitly use --allow-unverified-source"
            )
        return "UNVERIFIED_ARCHIVE"

    try:
        status_output = command_output(["git", "status", "--porcelain", "--untracked-files=all"], source)
        commit = command_output(["git", "rev-parse", "HEAD"], source).lower()
        origin = command_output(["git", "remote", "get-url", "origin"], source)
    except (OSError, subprocess.CalledProcessError) as error:
        raise BootstrapError(f"Unable to inspect Boilerplate Git state: {error}") from error
    if origin not in OFFICIAL_ORIGINS:
        raise BootstrapError(f"Boilerplate origin is not the official repository: {origin}")
    if status_output:
        raise BootstrapError("Boilerplate checkout is dirty; use a clean checkout and do not bypass it")
    if expected_commit and commit != expected_commit.lower():
        raise BootstrapError(f"Boilerplate commit {commit} does not match required {expected_commit.lower()}")
    return commit


def validate_target(target: Path) -> bool:
    if not target.exists():
        return False
    if not target.is_dir():
        raise BootstrapError(f"Target is not a directory: {target}")
    entries = {path.name for path in target.iterdir()}
    unexpected = sorted(entries - KNOWLEDGE_ONLY_ENTRIES)
    if unexpected:
        raise BootstrapError("Target already contains application files: " + ", ".join(unexpected))

    meaningful = entries - {".git", ".gitignore", ".DS_Store"}
    if meaningful:
        if not {"AGENTS.md", ".agents", ".signals"}.issubset(entries):
            raise BootstrapError("Non-empty target is not a recognizable installed Signals knowledge package")
        readme = target / "README.md"
        if readme.exists() and "# EMIT Signals Codex Developer Package" not in readme.read_text(encoding="utf-8"):
            raise BootstrapError("Refusing to replace a non-package README.md")
    return bool(meaningful)


def copy_knowledge_package(package_root: Path, staging: Path) -> None:
    ignore_cache = shutil.ignore_patterns(".DS_Store", "Thumbs.db", "__pycache__", "*.pyc")

    def ignore_local_files(directory: str, names: list[str]) -> set[str]:
        folder = Path(directory)
        ignored = ignore_cache(directory, names)
        if folder == package_root / ".signals":
            ignored.update(name for name in names if name.casefold() == "project")
        for name in names:
            if name not in ignored and (folder / name).is_symlink():
                raise BootstrapError(f"Knowledge package contains a symlink: {(folder / name).relative_to(package_root)}")
        return ignored

    for entry_name in sorted(PACKAGE_ENTRIES):
        source = package_root / entry_name
        if not source.exists():
            raise BootstrapError(f"Knowledge package entry is missing: {source}")
        if source.is_symlink():
            raise BootstrapError(f"Knowledge package contains a symlink: {entry_name}")
        destination = staging / entry_name
        if source.is_dir():
            shutil.copytree(
                source,
                destination,
                ignore=ignore_local_files,
            )
        else:
            shutil.copy2(source, destination)


def transformed_component(component: str, namespace: str) -> str:
    return namespace + component[3:] if component.startswith("App.") else component


def transformed_relative_path(relative: Path, namespace: str) -> Path:
    return Path(*(transformed_component(part, namespace) for part in relative.parts))


def transform_text(text: str, namespace: str, display_name: str, slug: str) -> str:
    database_name = slug.replace("-", "_")
    text = re.sub(r"\bApp\.", f"{namespace}.", text)
    text = text.replace("Acme.Client.Web", f"{namespace}.Web")
    text = text.replace("admin@acme.com", f"admin@{slug}.invalid")
    text = text.replace("local.acme.com", "localhost")
    text = text.replace("qa.acme.com", f"qa.{slug}.invalid")
    text = text.replace("app.acme.com", f"{slug}.invalid")
    text = text.replace("sql.acme.com", "CHANGE_ME")
    text = text.replace("acme.db", database_name)
    text = text.replace("acme.usr", "CHANGE_ME")
    text = re.sub(r"\bACME\b", display_name, text)
    text = re.sub(r'("(?:Uid|Pwd|Password)"\s*:\s*)"[^"]*"', r"\1null", text)
    return text


def copy_to_staging(source: Path, staging: Path, namespace: str, display_name: str, slug: str) -> None:
    for source_path in sorted(source.rglob("*")):
        relative = source_path.relative_to(source)
        if any(part in IGNORED_PARTS for part in relative.parts) or source_path.name in IGNORED_FILES:
            continue
        if relative == Path("README.md"):
            continue
        target_relative = transformed_relative_path(relative, namespace)
        target_path = staging / target_relative
        if source_path.is_dir():
            target_path.mkdir(parents=True, exist_ok=True)
            continue
        target_path.parent.mkdir(parents=True, exist_ok=True)
        if source_path.suffix.lower() in TEXT_SUFFIXES:
            try:
                text = source_path.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError as error:
                raise BootstrapError(f"Expected UTF-8 text file: {relative}") from error
            target_path.write_text(transform_text(text, namespace, display_name, slug), encoding="utf-8")
            os.chmod(target_path, stat.S_IMODE(source_path.stat().st_mode))
        else:
            shutil.copy2(source_path, target_path)


def regenerate_solution_guids(solution: Path) -> None:
    text = solution.read_text(encoding="utf-8")
    identifiers = {match.group("guid").upper() for match in PROJECT_LINE_PATTERN.finditer(text)}
    identifiers.update(match.group("guid").upper() for match in SOLUTION_GUID_PATTERN.finditer(text))
    replacements = {identifier: str(uuid.uuid4()).upper() for identifier in sorted(identifiers)}
    for old, new in replacements.items():
        text = re.sub(re.escape(old), new, text, flags=re.IGNORECASE)
    text = re.sub(
        r"\s*GlobalSection\(SubversionScc\)\s*=\s*preSolution.*?EndGlobalSection\s*",
        "\n",
        text,
        flags=re.DOTALL,
    )
    solution.write_text(text, encoding="utf-8")


def remove_solution_block(text: str, project_name: str) -> tuple[str, str]:
    pattern = re.compile(
        rf'^Project\("\{{[0-9A-Fa-f-]{{36}}\}}"\)\s*=\s*"{re.escape(project_name)}",.*?'
        r'"\{(?P<guid>[0-9A-Fa-f-]{36})\}"\r?\nEndProject\r?\n',
        flags=re.MULTILINE,
    )
    match = pattern.search(text)
    if not match:
        raise BootstrapError(f"Cannot find solution entry to remove: {project_name}")
    return text[: match.start()] + text[match.end() :], match.group("guid")


def prune_hosts(staging: Path, namespace: str, retained_hosts: tuple[str, ...]) -> None:
    removed = [host for host in HOST_PATHS if host not in retained_hosts]
    if not removed:
        return
    solution = staging / "00 Solution" / f"{namespace}.sln"
    text = solution.read_text(encoding="utf-8")
    removed_guids: list[str] = []
    for host in removed:
        suffix = host.capitalize()
        text, project_guid = remove_solution_block(text, f"{namespace}.{suffix}")
        text, folder_guid = remove_solution_block(text, HOST_LABELS[host])
        removed_guids.extend((project_guid, folder_guid))
        host_path = staging / HOST_PATHS[host]
        if not host_path.is_dir():
            raise BootstrapError(f"Cannot find host directory to remove: {HOST_PATHS[host]}")
        shutil.rmtree(host_path)
    for guid in removed_guids:
        text = re.sub(rf"^.*\{{{re.escape(guid)}\}}.*(?:\r?\n|$)", "", text, flags=re.MULTILINE | re.IGNORECASE)
    solution.write_text(text, encoding="utf-8")


def write_project_readme(
    staging: Path, namespace: str, display_name: str, commit: str, retained_hosts: tuple[str, ...]
) -> None:
    solution = f"00 Solution/{namespace}.sln"
    text = f"""# {display_name}

EMIT Signals application bootstrapped from the official Signals Boilerplate revision `{commit}`.

Initial hosts: {", ".join(host.capitalize() for host in retained_hosts)}.

## Build

```bash
dotnet restore "{solution}"
dotnet build "{solution}"
```

## Configuration

Tracked configuration contains non-secret placeholders. Supply database/provider credentials through the repository's approved secret mechanism before running provider-dependent hosts or tests.

## Development guidance

Read `AGENTS.md` before changing application code. Signals framework and architecture knowledge is under `.signals/`, with procedural workflows under `.agents/skills/`.
"""
    (staging / "README.md").write_text(text, encoding="utf-8")


def append_project_agents(root: Path, namespace: str, display_name: str, retained_hosts: tuple[str, ...]) -> None:
    path = root / "AGENTS.md"
    if not path.is_file():
        raise BootstrapError("The installed knowledge package has no root AGENTS.md")
    text = path.read_text(encoding="utf-8")
    marker = "## Bootstrapped project facts"
    if marker in text:
        raise BootstrapError("AGENTS.md already contains bootstrapped project facts")
    hosts = ", ".join(host.capitalize() for host in retained_hosts)
    addition = f"""

{marker}

- Product name: `{display_name}`
- Root namespace: `{namespace}`
- Solution: `00 Solution/{namespace}.sln`
- Initial hosts: `{hosts}`
- Provider selections and product domains remain explicit project decisions until recorded here.
- Build command: `dotnet build \"00 Solution/{namespace}.sln\"`
- Test command: `dotnet test \"00 Solution/{namespace}.sln\"`
"""
    path.write_text(text.rstrip() + addition, encoding="utf-8")


def validate_staging(staging: Path, namespace: str, retained_hosts: tuple[str, ...]) -> None:
    solution = staging / "00 Solution" / f"{namespace}.sln"
    if not solution.is_file():
        raise BootstrapError(f"Renamed solution is missing: {solution.relative_to(staging)}")
    projects = sorted(staging.rglob("*.csproj"))
    expected_projects = len(REQUIRED_TEMPLATE_PATHS) - 4 + len(retained_hosts)
    if len(projects) != expected_projects:
        raise BootstrapError(f"Expected {expected_projects} projects, found {len(projects)}")

    violations: list[str] = []
    for path in staging.rglob("*"):
        relative = path.relative_to(staging)
        if path.is_symlink():
            violations.append(f"symlink: {relative}")
        if relative.parts[0] in {".agents", ".signals"}:
            continue
        if path.name.startswith("App."):
            violations.append(f"unrenamed path: {relative}")
        if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
            text = path.read_text(encoding="utf-8")
            if re.search(r"\bApp\.", text):
                violations.append(f"unrenamed App.* token: {relative}")
            if re.search(r"acme", text, flags=re.IGNORECASE):
                violations.append(f"sample ACME token: {relative}")
            if re.search(r'"(?:Uid|Pwd|Password)"\s*:\s*"[^"]+"', text):
                violations.append(f"non-null tracked credential field: {relative}")
    if violations:
        raise BootstrapError("Staged output failed safety checks:\n- " + "\n- ".join(violations))

    solution_text = solution.read_text(encoding="utf-8")
    for project in projects:
        if project.name not in solution_text:
            violations.append(f"solution does not reference: {project.relative_to(staging)}")
    for host in HOST_PATHS:
        present = (staging / HOST_PATHS[host]).exists()
        if present != (host in retained_hosts):
            violations.append(f"host selection was not applied coherently: {host}")
    if violations:
        raise BootstrapError("Staged output failed solution checks:\n- " + "\n- ".join(violations))


def merge_staging(staging: Path, target: Path, target_has_package: bool) -> None:
    target.mkdir(parents=True, exist_ok=True)
    collisions = []
    for child in staging.iterdir():
        destination = target / child.name
        if destination.exists() and not (target_has_package and child.name == "README.md"):
            collisions.append(child.name)
    if collisions:
        raise BootstrapError("Refusing to overwrite target entries: " + ", ".join(sorted(collisions)))

    for child in sorted(staging.iterdir(), key=lambda item: item.name):
        destination = target / child.name
        if target_has_package and child.name == "README.md":
            destination.write_text(child.read_text(encoding="utf-8"), encoding="utf-8")
        else:
            shutil.move(str(child), str(destination))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--boilerplate", required=True, type=Path, help="Clean local Signals Boilerplate checkout")
    parser.add_argument("--target", required=True, type=Path, help="Empty or knowledge-package-only project root")
    parser.add_argument("--root-namespace", required=True, help="Dot-separated PascalCase namespace, e.g. Emit.Care")
    parser.add_argument("--display-name", help="Human-facing product name; defaults to the final namespace segment")
    parser.add_argument("--project-slug", help="Lowercase DNS-safe slug; derived from display name by default")
    parser.add_argument(
        "--hosts",
        default="web,worker,migrator",
        help="Comma-separated retained hosts: web, worker, migrator (default: all)",
    )
    parser.add_argument("--expected-commit", help="Required 40-character Boilerplate commit")
    parser.add_argument(
        "--knowledge-package",
        type=Path,
        help="Deployable dist directory; auto-detected when this script is run from the package",
    )
    parser.add_argument(
        "--allow-unverified-source",
        action="store_true",
        help="Allow an archive without Git metadata; never bypasses a dirty or mismatched Git checkout",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source, target, namespace, display_name, slug = validate_arguments(args)
    retained_hosts = tuple(host for host in HOST_PATHS if host in {item.strip().lower() for item in args.hosts.split(",")})
    requested_hosts = {item.strip().lower() for item in args.hosts.split(",") if item.strip()}
    unknown_hosts = sorted(requested_hosts - HOST_PATHS.keys())
    if unknown_hosts:
        raise BootstrapError("Unknown --hosts value(s): " + ", ".join(unknown_hosts))
    if not retained_hosts:
        raise BootstrapError("--hosts must retain at least one of: web, worker, migrator")
    target_has_package = validate_target(target)
    package_root = resolve_knowledge_package(args.knowledge_package, target, target_has_package)
    if not target_has_package and (package_root == target or package_root in target.parents or target in package_root.parents):
        raise BootstrapError("Knowledge package and empty target directories must not contain one another")
    expected_commit = args.expected_commit or expected_commit_from_package(package_root)
    if expected_commit and not re.fullmatch(r"[0-9a-fA-F]{40}", expected_commit):
        raise BootstrapError("--expected-commit must be a full 40-character Git commit")
    commit = validate_template(source, expected_commit, args.allow_unverified_source)

    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f".{target.name}.signals-bootstrap-", dir=str(target.parent)) as temp_name:
        staging = Path(temp_name)
        copy_to_staging(source, staging, namespace, display_name, slug)
        if not target_has_package:
            copy_knowledge_package(package_root, staging)
        prune_hosts(staging, namespace, retained_hosts)
        regenerate_solution_guids(staging / "00 Solution" / f"{namespace}.sln")
        write_project_readme(staging, namespace, display_name, commit, retained_hosts)
        if not target_has_package:
            append_project_agents(staging, namespace, display_name, retained_hosts)
        validate_staging(staging, namespace, retained_hosts)
        merge_staging(staging, target, target_has_package)

    if target_has_package:
        append_project_agents(target, namespace, display_name, retained_hosts)

    print(f"Signals project created at: {target}")
    print(f"Root namespace: {namespace}")
    print(f"Boilerplate revision: {commit}")
    print(f"Solution: {target / '00 Solution' / (namespace + '.sln')}")
    print(f"Retained hosts: {', '.join(retained_hosts)}")
    print("Tracked credential fields were neutralized; configure providers before runtime tests.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BootstrapError as error:
        print(f"ERROR: {error}")
        raise SystemExit(2)
