# Transport, Core, Domain, and storage validation

**Classification:** CANONICAL (approved pattern 28).

Validate public binding/shape in Web and sanitize untrusted DTO strings. Inventory every Core process precondition and express the complete set as focused, null-safe specifications—including referenced-resource existence, caller access/ownership, current state, relationships, conflicts, limits, and complex business rules. Order dependent rules as root/shape → existence → access/ownership → state → remaining constraints; preserve authorization/non-disclosure semantics. Keep pure invariants in Domain; use guards only for request-independent context admission; enforce race-sensitive invariants with constraints/atomic repository operations; validate provider protocols in adapters.

Order root/null rules before dependent inputs. Use execute-all only for independent rules whose arguments are safe to evaluate. Keep validation side-effect free.

Do not treat sanitation as validation, use guards for typed request/business authorization, perform check-then-write uniqueness without a constraint, or put writes/remote effects in validation.

Consult [validation](../framework/validation.md), then apply [`signals-validation`](../../../.agents/skills/signals-validation/SKILL.md).
