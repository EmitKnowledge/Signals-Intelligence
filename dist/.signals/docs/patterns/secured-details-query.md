# Secured and scoped details query

**Classification:** CANONICAL (approved pattern 16).

Use a descriptively named explicit GET adapter when identity/response mapping matters. Use a directly secured Core query whose ordered specifications validate the identifier, resource existence, and caller visibility (or combine existence/visibility when disclosure is forbidden); enforce tenant/owner scope in the repository, return a secret-free Core/public projection, and model absence explicitly.

Choose 403 versus 404 according to product security policy. Auto exposure is limited to intentionally public/trusted pass-through contracts.

Do not return successful null payloads by accident, load unrestricted entities then filter only in Web, serialize persistence entities, or rely on undocumented perimeter security.

Consult [authorization](../framework/authorization.md) and [feature placement](../architecture/feature-placement.md); apply [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md).
