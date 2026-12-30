# Frontend UI design

Start with the decision the user must make. Use the [frontend workflow](workflow.md) to find the host and the [guardrails](guardrails.md) to preserve scope, access and data boundaries.

## Compose with existing components

Apply [application-wide UI consistency](ui-consistency.md) before choosing a layout or variant. Identify the shared source, the comparable screen and any explicit exceptions.

| Evidence | Decision |
|---|---|
| Approved component fits the behavior | Name the variant and the behavior it supplies. Describe only the feature-specific content, callbacks and states. |
| Component supports a documented extension | Prefer its existing slot, property or composition point. Check the resulting semantics, layout and focus order. |
| A required capability is missing | Describe the gap and propose the smallest accessible alternative. Identify affected consumers and the decision owner before changing a shared default. |
| Existing pattern conflicts with a requirement | Cite both, explain the user impact and mark the resolution as proposed. Frequency alone cannot establish approval. |

Separate host responsibilities such as focus containment and layout from feature responsibilities such as selecting the affected record, preserving a draft and reporting the outcome. Keep the service authoritative for permission and completion. Consult [API consumption](api-consumption.md) when a response determines the next state.

## Make the action understandable

- Put the object and consequence near the decision. Use a specific verb for the primary action. Keep an exit distinct from any business action that also uses the word “cancel”.
- Preserve the host's spacing, typography, emphasis, icon and feedback conventions. Choose semantic variants by actual consequence. Describe labels, icons and text that convey meaning without relying on color alone.
- Include only information needed for this task. Keep sensitive values out of examples and avoid disclosing protected details through errors or empty states.
- Reuse localized terms and approved messages. Specify variables, plural cases and meaningful fallback text where needed. Keep proposed wording separate from approved translations.

## Design for different ways of interacting

| Concern | Behavior to specify |
|---|---|
| Keyboard and focus | Logical order, entry and exit targets, visible focus, activation and escape behavior. Provide alternatives for gestures and hover-only actions. |
| Assistive feedback | Accessible name, role, state and description. Associate field errors with controls. Decide how pending, failure and success are announced without duplicate announcements or unnecessary focus movement. |
| Narrow layout and zoom | Preserve reading and action order when reflowing. Keep essential context and actions reachable with the on-screen keyboard open. Identify the scrolling region and prevent sticky elements from hiding focused controls. |
| Wide layout and long content | Limit line length where appropriate. Allow translated labels, names and errors to wrap. Avoid truncating the detail that distinguishes one record from another. Respect supported text directions. |
| Motion and input | Keep actions usable with reduced motion, touch and keyboard. Avoid conveying completion only through animation. |

## Decide what happens after the action

Follow the actual state owner through dismissal, navigation and updates. Distinguish a validation error before submission, a definite rejection and an uncertain outcome after transmission. For each, describe what remains visible, what can be edited, who can retry and what evidence permits that retry. For queued work distinguish acknowledgment from completion. Leave unsupported recovery paths open for a product or service decision.
