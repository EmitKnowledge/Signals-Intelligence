---
name: signals-bootstrap-project
description: Bootstrap a new EMIT Signals application from the official Signals Boilerplate, including guarded acquisition, safe working-tree copy, App.* namespace/project renaming, solution GUID regeneration, sample credential sanitization, host/provider selection, project-specific instructions, and baseline build/test verification. Use when creating, scaffolding, initializing, or setting up a new Signals solution or repository from scratch; do not use for adding a feature to an established application.
---

# Bootstrap a Signals project

## Purpose

Create a new application from the exact Signals Boilerplate revision represented by this knowledge package. Treat Boilerplate as a starting graph, not unquestioned production policy; apply the packaged architecture refinements before declaring the project ready.

## Gather decisions

Obtain or infer only safe facts before writing:

- destination repository root, application name, root namespace, and display name;
- required executables: Web, Worker, Migrator;
- exact .NET/Signals cohort or explicit upgrade scope;
- database, DI, authentication/security, channel, scheduler, cache, logging, localization, and integration providers;
- initial domains and whether the sample Users/Companies/Example integration should be retained, adapted, or removed;
- deployment topology, especially Worker replica count and delivery/overlap requirements;
- approved secret/configuration mechanism and build/test commands.

Do not invent a provider, credential, tenant model, reliability protocol, or deployment topology. A namespace and destination are required before copying. Other unresolved choices may be left visible, but setup is not complete until every included host has an intentional provider/configuration plan.

## Read before setup

Read [`SOURCES.md`](../../../.signals/metadata/SOURCES.md) for the pinned Boilerplate revision, then read [canonical structure](../../../.signals/docs/architecture/canonical-solution-structure.md), [dependency rules](../../../.signals/docs/architecture/dependency-rules.md), [application startup](../../../.signals/docs/architecture/application-startup.md), [naming](../../../.signals/docs/architecture/naming-and-namespaces.md), and [testing architecture](../../../.signals/docs/architecture/testing-architecture.md). Apply the [version gate](../../../.signals/docs/architecture/signals-version-compatibility.md) if the requested cohort differs.

## Acquire Boilerplate

1. Inspect the destination. Refuse to overlay an existing application. A new Git repository containing only this knowledge package is acceptable.
2. Prefer a clean user-provided checkout when its origin and commit match `SOURCES.md`.
3. Otherwise clone <https://github.com/EmitKnowledge/Signals-Boilerplate.git> into a temporary directory and check out the recorded commit. Request network approval when required.
4. Never edit the source checkout and never copy its `.git`, `.vs`, `bin`, `obj`, user-state, or cache artifacts.
5. Do not silently use a newer Boilerplate revision. A revision change requires compatibility review and knowledge metadata update.

## Materialize safely

Use the bundled [`bootstrap_from_boilerplate.py`](scripts/bootstrap_from_boilerplate.py):

```bash
python3 .agents/skills/signals-bootstrap-project/scripts/bootstrap_from_boilerplate.py \
  --boilerplate <temporary-boilerplate-checkout> \
  --target <project-root> \
  --root-namespace <Company.Product> \
  --display-name "<Product name>" \
  --hosts web,migrator
```

The script must pass before manual edits. It:

- accepts only an empty destination or one containing the installed Signals knowledge package;
- installs reusable knowledge in an empty destination and excludes the source application's **.signals/project/** notes. An existing target retains its own package and project notes.
- verifies a clean pinned Git checkout when repository metadata is available;
- copies the Boilerplate working tree without upstream Git/build artifacts;
- renames `App.*` projects, paths, namespaces, assembly scan prefixes, and solution references;
- retains only the Web, Worker, and/or Migrator hosts named by `--hosts`, pruning their project, solution, and directory entries coherently;
- regenerates project and solution instance GUIDs while preserving Visual Studio project-type GUIDs;
- removes legacy Subversion solution metadata;
- neutralizes sample emails, domains, database users/passwords, and known sample credentials;
- records the initial project facts in root `AGENTS.md`;
- validates project count, host selection, project references, renamed tokens, and output safety before merging.

The default is `--hosts web,worker,migrator`; always pass the intended set explicitly. Host pruning does not choose or remove communication/provider packages inside retained hosts. For example, SQL Server persistence and an MSSQL communication channel are separate choices and must be decided separately.

If the source is a verified archive rather than a Git checkout, use `--allow-unverified-source` only after independently confirming its provenance. Never use that option merely to bypass a revision mismatch or dirty checkout.

## Reconcile the scaffold

1. Inspect the complete renamed solution and run `dotnet sln "00 Solution/<RootNamespace>.sln" list`.
2. Restore and build the renamed, host-selected baseline before pruning sample business code. If dependency retrieval is unavailable, do not let restore run indefinitely: stop it, record build verification as blocked, and continue only with the script's structural checks and `dotnet sln ... list` until restore can run with an approved package source.
3. Confirm the selected executables and aspects. Use `--hosts` during materialization rather than deleting hosts ad hoc.
4. Treat Boilerplate Users, Companies, migrations, resources, and Example integration as instructional sample functionality. Retain them only when they match the requested product; otherwise remove or replace the complete graph after the baseline build.
5. Preserve Web/Core/Contracts/Infrastructure/Integrations dependency direction. Tighten explicit host scan roots and project references to the resulting graph.
6. Configure each retained provider intentionally. Keep secrets out of tracked files; replace safe placeholders through the repository's approved secret/configuration mechanism.
7. If Worker is retained, replace scaffolding shutdown with bounded intake/drain/provider close behavior and apply the reliability design gate before claiming durable delivery or cross-replica no-overlap.
8. Complete the generated project-facts section in root `AGENTS.md` with the repository-specific details from [`PROJECT-AGENTS.template.md`](../../../.signals/templates/PROJECT-AGENTS.template.md); do not duplicate generic Signals guidance.

## Verify

Run and record:

1. a search for residual `App.*`, `ACME`/sample-domain, credential, absolute-path, and old project-name tokens;
2. solution listing and project-reference resolution;
3. `dotnet restore` and `dotnet build` for the solution;
4. tests that do not require unresolved external infrastructure;
5. configured SQL/provider/Web/Worker/startup tests once their safe test resources exist;
6. an architecture review against canonical structure, dependency rules, host discovery, lifecycle, and the definition of done.

Do not report success if the solution only copies files, if sample credentials remain, if included hosts retain accidental providers or empty lifecycle behavior, if example business code is mistaken for product requirements, or if build/test failures are hidden.

## Handoff

Report the Boilerplate URL/commit, destination, namespace mapping, retained/removed projects and sample features, selected providers, configuration still required, files changed after materialization, commands/tests run, results, and unresolved architecture or operational decisions.
