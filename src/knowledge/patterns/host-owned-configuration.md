# Host-owned typed configuration

**Classification:** CANONICAL (approved pattern 6).

Put dependency-light typed documents and validation in Configuration. Each executable selects sources, precedence, providers, aspects, and scan assemblies before bootstrap. Core may read stable application policy from Configuration; use a narrow Core port when the value is dynamic, substitutable, or provider-shaped.

Do not select providers in Core, treat static configuration as request state, commit secrets, call file-provider `Update`, use hot-path `ReloadOnAccess` without intent, or bootstrap a utility/Migrator more broadly than needed.

Consult [configuration](../docs/signals/configuration.md), [startup](../docs/architecture/application-startup.md), and [dependency rules](../docs/architecture/dependency-rules.md).
