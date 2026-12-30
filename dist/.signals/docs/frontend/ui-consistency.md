# Application-wide UI consistency

Equivalent screens and controls in the same application use the same layout rules, shared components, variants and visual states unless explicitly directed otherwise. Match the purpose, theme, density and breakpoint before comparing dimensions. Different content can change natural height. A compact toolbar and a full-width form can use different approved sizes.

## Establish the baseline

1. Locate the active shell, theme provider, design tokens or variables, component library and documented variants. Follow imports, wrappers, utility configuration and style overrides to the source of each relevant value. Check how themes and responsive rules change it.
2. Compare the nearest approved screen of the same type and a second consumer when available. Include a consumer using default props for a shared change. A screenshot shows appearance only. Confirm the actual component, semantics and supported states.
3. Record the relevant source, rule, intended reuse and evidence gaps. Prefer an approved shared definition over an isolated override. If documented and rendered behavior disagree, identify the responsible layer and flag the difference. Avoid promoting an accidental exception to a standard.
4. If a shared rule is absent, propose a single reusable definition consistent with the surrounding scale. Label names and values as proposals. Keep existing public variants compatible. A focused task does not authorize restyling unrelated screens.

## Reuse dimensions and spacing

| Surface | Compare at equivalent widths and states |
|---|---|
| Application shell | Content width and maximum width, alignment, navigation rail, header height, grid columns, gutters, outer margins and breakpoint changes |
| Page and section | Title and action alignment, vertical section gaps, card padding, dividers, corners, borders, elevation and footer placement |
| Forms and lists | Label alignment, field widths, control heights, row density, cell padding, helper and error spacing, toolbar gaps and pagination |
| Controls and overlays | Internal padding, icon size and gap, type scale, line height, radius, focus treatment, dialog width, body padding and action spacing |

Use the host's layout primitives and spacing scale. Let the parent own spacing between siblings and the component own its internal padding. Check for doubled gutters from nested containers and stacked margins. Preserve reflow, text enlargement, accessible target areas and long labels. Avoid fixed heights that clip content just to match a screenshot.

## Use shared color and style variables

Trace the semantic role through the active theme to the existing variable, utility or component property. Reuse roles for surfaces, text, borders, links, focus, emphasis and feedback. Pair text and icons with the correct background and border for each state. Use the same rule in every supported theme, even when resolved colors differ.

Avoid copied hex values, new aliases for existing tokens, arbitrary spacing values, page-specific overrides of component internals and parallel styles for identical controls. A local literal that happens to match today can diverge after a theme change. If a token is missing, propose its role, owner, theme mappings and affected consumers before introducing it.

## Inventory the supported variants

For each affected family, identify the default and all supported appearances, semantic tones, sizes, states and restrictions from the real component API. For a whole-application audit cover every family in scope. For a single change select from that inventory and show the relevant entries. Distinguish supported, missing, deprecated and explicitly excluded combinations.

Use these dimensions to organize the inventory. Names below illustrate roles. Map them to the application's actual names and document any missing ones.

| Family | Appearance and meaning | Dimensions and states |
|---|---|---|
| Buttons and icon actions | Primary, secondary, outline, quiet or link treatments. Neutral, success, warning, danger or other supported tones. Use emphasis for action priority and tone for consequence. | Small, medium/default and large where supported. Record height, padding, type, icon and gap for each. Include hover, focus-visible, pressed, loading and disabled. |
| Pills, badges, tags and chips | Map the same status to the same label, icon and foreground/background/border roles. Capture neutral, primary, secondary, info, success, warning and danger where offered. Distinguish status from selectable or removable items. | Include every supported size and density. Check wrapping, selected state, remove target and keyboard focus only for interactive variants. |
| Switches, checkboxes and radios | Use the same shared implementation for each semantic role across screens. Preserve track, thumb, indicator, checkmark, label alignment and spacing. Keep independent selection distinct from an immediate on/off setting and mutually exclusive choices. | Match the size and hit area for the same context. Compare off/on or unchecked/checked, mixed where supported, hover, focus-visible, disabled, read-only and invalid states. |
| Inputs, selects and related controls | Reuse the field wrapper, label, required marker, placeholder, help, error and validation treatments. | Match the adopted control sizes, adornment spacing, disabled, read-only, focused, filled and invalid states. |

Record which dimensions may be combined. A success pill does not imply a success button exists. A normal primary button should not become green just because the action can succeed. If the request calls for expanding a family, propose the missing combinations centrally with defaults, usage rules and state behavior. Avoid generating a full cross-product of unsupported options.

## Check consistency and exceptions

Compare the same role and variant on representative screens at matching breakpoints, themes and interaction states. Check the source bindings, then compare resolved styles and rendered behavior where execution is authorized. Include default and explicit sizes, keyboard focus, spacing, contrast and non-color cues. Confirm that a shared change leaves unrelated variants intact. Record untested combinations and distinguish inspected source from measured output.

For an explicit exception, capture the direction, exact screen or control, changed property and unaffected defaults. Keep it scoped through a supported variant or composition point. Preserve semantics, legibility and accessible interaction. Report unexplained differences with the source of the baseline and the user-visible impact. When the baseline cannot be established, report uncertainty and avoid prescribing arbitrary values.
