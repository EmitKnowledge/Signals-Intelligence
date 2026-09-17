# Solution Design template

Use this structure for every final design. Preserve the supplied ticket description and business requirements exactly. Replace bracketed guidance and remove irrelevant affected-area subsections.

## Contents

- Ticket details and preserved business requirements
- Architecture overview and affected components
- Target-state data flow
- Validation and testing plan
- Executable task breakdown
- Risks, considerations, and evidence summary

````markdown
# Ticket details

- **Ticket ID**: [preserve supplied value]
- **Ticket Title**: [preserve supplied value]
- **Ticket Type**: [preserve supplied value]
- **Description**:

[Preserve supplied description]

---

# Business requirements covered

1. [Preserve supplied requirement; reference as BR-1 in the design]
2. [Preserve supplied requirement; reference as BR-2 in the design]

---

# Proposed solution

## Architecture / design overview

[Summarize observed current state, required delta, and proposed target architecture. Cite current-state and reuse claims inline. Include a BR traceability table when useful.]

`ASSUMPTION:` [Only when necessary.]

`INFERENCE:` [Include inspected evidence/search scope.]

`OPEN QUESTION:` [State the unresolved technical or product decision without changing a BR.]

## Affected Areas / components

### Processes

#### [CHANGE] ExistingProcess

- **Path**: `relative/path/ExistingProcess.cs`
- **Current responsibility**: [evidence-backed statement]
- **Proposed responsibility**: [target behavior]
- **Inputs / outputs**: [...]
- **Caller / child processes / dependencies**: [...]
- **Validation / authorization / errors**: [...]
- **Persistence / integrations / reliability**: [...]
- **Business requirements**: BR-1

[Evidence: relative/path/ExistingProcess.cs:L20-L86 — ExistingProcess]

#### [CREATE - proposed] NewProcess

- **Proposed path**: `relative/path/NewProcess.cs` [only when supported by cited convention]
- **Responsibility**: [...]
- **Inputs / outputs / dependencies**: [...]
- **Business requirements**: BR-2

### Entities

[Use CREATE / CHANGE / DELETE / MERGE / SPLIT / RENAME / REUSE and cite existing artifacts.]

### Database

[Describe tables, columns, constraints, indexes, relationships, migrations, existing-data handling, and compatibility.]

### Repositories

[Describe contracts, implementations, methods, queries, mapping, paging, and transaction implications.]

### API

[Describe endpoint/API process, request, response, auth, validation, errors, idempotency, paging, and compatibility.]

### Frontend / Bot

[Describe views/components/dialogs, state, controls, API calls, validation, loading/saving, and errors.]

### Integrations

[Describe contracts, implementations, endpoints, models, auth, configuration, normalization, retries, and timeouts.]

### Configuration

[Describe definitions and consumers. Never include secret values.]

### Resources / templates

[Describe affected resources, Razor templates, prompts, localization, or files.]

### Scheduled / background processing

[Describe triggers, message identity, delivery, retries, idempotency, overlap, host registration, and compatibility.]

## Data flow

```text
[Actor/trigger]
    -> [entry point]
    -> [process and validation]
    -> [persistence/integration]
    -> [result/background continuation]
```

Supporting current-state/reuse evidence:

- [Existing component or behavior]  
  [Evidence: relative/path/File.cs:L10-L50]

---

# Validation and testing plan

- **BR-1 — [scenario]**: [test layer, setup, action, expected result, and side effects]
- **BR-2 — [scenario]**: [...]
- **Compatibility / regression**: [...]

[Cite existing test conventions or fixtures when referenced.]

---

# Tasks breakdown

* [ ] Task 1: [Executable change] (BR-1; [CREATE/CHANGE/etc.])
* [ ] Task 2: [Executable change] (BR-2; [CREATE/CHANGE/etc.])
* [ ] Task 3: [Add and run named validation scenarios]

---

# Risks / considerations

- **Risk**: [Evidence-backed current condition or labelled inference]
  - **Evidence / classification**: [citation, `INFERENCE:`, or `ASSUMPTION:`]
  - **Implication**: [...]
  - **Proposed mitigation**: [...]

---

# Evidence summary

* [Primary implementation artifact]  
  `[Evidence: relative/path/File.cs:L1-L100 — Symbol]`
* [Schema/migration/test/instruction artifact]  
  `[Evidence: relative/path/File.cs:L20-L80]`
````

The Evidence Summary is a compact audit trail, not a replacement for inline evidence beside material current-state claims.
