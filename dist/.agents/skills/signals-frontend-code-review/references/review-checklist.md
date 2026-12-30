# Select checks from the diff

Start with what changed and who can observe it. Choose the relevant rows. Do not produce a checklist transcript.

| Trigger | Evidence to follow | Decision |
|---|---|---|
| Copy, labels or formatting | Translation key, substitutions, plural rules, fallback and rendered accessible name | Does any supported locale lose meaning, expose a raw key or make an action indistinguishable? |
| Styles or layout | Selector reach, computed precedence, zoom, narrow layout, keyboard focus and long content | Is an action hidden, unreachable or visually ambiguous under a supported condition? |
| Shared component | Input defaults, emitted payload, slots, forwarded attributes, parent listeners and a second consumer | Does the old caller still receive its documented behavior? |
| Store, hook or subscription | Initial owner, updates, identity changes, disposal and re-entry | Can the wrong record appear, or can a single event cause multiple effects? |
| Form or mutation | Validation, pending state, keyboard and pointer submission, rejection, uncertain completion and recovery | Can an accepted edit disappear or a write be repeated? Distinguish repeated requests from repeated server effects. |
| Identity or permissions | Actor change, cache partitioning, denial, redirect and server enforcement | Is prior data still visible after the context changes? Is denial interpreted correctly? |
| External input or rendering | Origin of values, transformations, escaping, destination validation, storage and logs | Does the change bypass the established protection for the actual output context? Avoid including sensitive values in evidence. |
| Client or endpoint | Base URL, method, serializer, generated definition, transport, status and application result | Is a reachable caller incompatible? Check supported versions, omitted fields and mapping before asserting a mismatch. |
| Rendering, routing or build | Direct entry, navigation, asset paths, deployment rules and active build entry | Does one supported entry path fail even though another works? |
| Expensive work | Frequency, input size, invalidation, retained resources and prior behavior | Is the added work observable or bounded by a verified constraint? |

For each candidate ask what would make it harmless. Check that explanation in the code. If multiple symptoms share the same cause, report one finding with all affected paths. If only the test is missing, specify the assertion that would settle the question.
