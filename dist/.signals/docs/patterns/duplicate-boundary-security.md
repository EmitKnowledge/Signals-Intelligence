# Security at public and directly callable Core boundaries

**Classification:** CANONICAL (approved pattern 3, conditional on direct-callability).

Put coarse authentication/role policy on the public endpoint. Classify each Core process as public entry, trusted-host entry, reusable secured child, or private implementation detail. Treat top-level host paths, direct mediator callers, reusable caller sets, and incomplete inventories as directly callable; enforce the required caller-independent policy in Core. Express ownership, participation, and durable actor/resource access as named specifications invoked from Core `Auth`, preserve non-disclosure/error semantics, and enforce mandatory data scope in repository queries.

An edge-only Core exception is valid only when every caller is inventoried, no top-level route/message/schedule/admin path exists, each parent establishes trust, the exception has a repository-owned record, and an architecture test guards it. Prefer a private method/Domain behavior when the step has no independent process value. Distributed `Work` must re-check required durable invariants because foreground attributes do not run there.

Do not use client actor fields, role membership as ownership, guards as resource authorization, or role-less `[SignalsAuthorize]` expecting provider permission lookup.

Consult [authorization](../framework/authorization.md), then apply [`signals-authorization`](../../../.agents/skills/signals-authorization/SKILL.md).
