# Example: basic outbound integration

## Request

Use Salesforce as a customer registry when a Signals process needs to look up a customer.

## Discover first

Map the actual repository. The logical roles below are not prescribed paths. Search for an existing customer lookup process, Core integration ports, provider projects, `[Import]`/`[Export]`, host scan roots, configuration, result conventions, and local-stub adapter tests.

## Architecture plan

```text
External system: Salesforce
Direction and trigger: Outbound, synchronous lookup
Business capability: Find a customer by an application-owned search key
Core contract: ICustomerRegistry plus provider-neutral lookup/result models
Provider adapter: one dedicated <Application>.Integrations.Salesforce project
Business Process: reuse or add FindCustomer
API exposure: none unless separately requested
Authentication: repository-approved Salesforce OAuth flow; secret supplied by deployment
Failure policy: typed not-found/invalid result; translated unavailable/rate-limit/system failure
Resilience: bounded read retry only for verified transient failures
Tests: process fake, local-stub adapter contract, startup/export, architecture
```

## Flow

```text
FindCustomer Business Process
    -> ICustomerRegistry
    <- Salesforce adapter
    -> Salesforce
```

Keep Salesforce request/response types, OAuth/token details, endpoints, API versions, and exceptions inside the provider project. The Core contract expresses customer lookup, not Salesforce REST resources. The host composes the exported adapter; the Business Process imports only `ICustomerRegistry`.

If this lookup becomes publicly accessible later, add an API Process that continues to `FindCustomer`; do not expose the Salesforce adapter directly.
