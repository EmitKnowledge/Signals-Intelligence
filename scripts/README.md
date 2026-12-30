# Distribution scripts

The maintainable knowledge source lives under `src/knowledge/`; `dist/` is generated and must not be edited by hand.

## Build and validate

```bash
python3 scripts/build-dist.py
```

The build recreates `dist/`, maps approved documentation and Skills into their deployable locations, externalizes pinned upstream source links, generates version metadata, excludes internal analysis/evaluation material, runs the reference-integrity audit, and performs an isolated copy-only self-containment test.

## Validate an existing package

```bash
python3 scripts/validate-dist.py --root dist --self-containment
```

Validation checks required files, all relative Markdown targets, root-relative paths in `AGENTS.md` and Skills, forbidden workspace references, absolute filesystem paths, empty/missing Skills, missing pattern dependencies, internal/evaluation leakage, and the isolated installed copy.

## Source maintenance

After rebuilding, run `python -B -m unittest discover -s scripts -p "test_*.py"` to check package isolation, non-empty Markdown, protected records and all three onboarding scopes. Validate release directories before installation. A populated application's `.signals/project/` belongs only to that application and fails release validation.

- Update `src/knowledge/package/VERSION` and `src/knowledge/metadata/build-metadata.json` together for a knowledge release.
- Update analysed commits and the build date when upstream evidence changes.
- Keep candidate patterns, audits, inventories, and human-review notes outside the runtime mappings.
- Add a rewrite only when the source and deployment mapping is deterministic. If a path cannot be mapped safely, update the source document or let validation fail.
