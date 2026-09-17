# Ordered host startup and graceful lifecycle

**Classification:** CANONICAL (approved pattern 31).

For each executable: establish environment; load and validate required typed configuration with documented precedence; select only needed aspects/providers; set compatible serialization; declare marker roots and verify their root-plus-direct-reference discovery graph; validate imports/exports; bootstrap once; then start requests/subscriptions/schedules.

On Worker shutdown, stop intake, allow a bounded operationally defined drain, and close channel/scheduler/provider resources. Keep Migrator on the smallest necessary bootstrap surface.

Do not bootstrap in a library, scan every DLL, include unused/test providers, start intake before validation/bootstrap, copy Web aspects into Worker, self-call HTTP for shared Core work, or leave production shutdown empty.

Consult [application startup](../docs/architecture/application-startup.md), [configuration](../docs/signals/configuration.md), and [dependency injection](../docs/signals/dependency-injection.md).
