# Curated example: data-access boundary

This example shows a Core-owned capability and an outward SQL adapter. It is intentionally narrow; use the project's existing database base classes and exact provider APIs.

## Core contract

```csharp
public interface IPatientReader
{
    MethodResult<Patient> GetVisibleById(int patientId, int tenantId);

    PagedPatients Search(PatientSearch query, int tenantId);
}
```

The contract expresses application capabilities. It does not expose SQL, connection types, Dapper, provider DTOs, or a public transport model.

## Outward adapter shape

```csharp
[Export(typeof(IPatientReader))]
internal sealed class PatientReader : IPatientReader
{
    public PagedPatients Search(PatientSearch query, int tenantId)
    {
        var orderBy = query.Sort switch
        {
            PatientSort.Name => "p.Name, p.Id",
            PatientSort.CreatedNewest => "p.CreatedOn DESC, p.Id",
            _ => "p.Name, p.Id"
        };

        // TenantId, search values, offset, and limit are parameters.
        // Row and count statements reuse the same mandatory scope/predicate.
        return ExecuteScopedSearch(query, tenantId, orderBy);
    }
}
```

Request text never becomes a SQL identifier. The adapter code selects a known order expression, while values remain parameters. Mandatory tenant/ownership scope is not an optional client filter.

## Local write boundary

```csharp
public interface IOrderWriter
{
    MethodResult<Order> CreateAggregate(NewOrder order);
}
```

`CreateAggregate` owns one explicit connection/transaction for the parent, children, and local audit/outcome records that form the same invariant. The process does not simulate atomicity with several independent repository calls. Remote provider effects remain outside this transaction unless a repository-specific approved protocol defines otherwise.

Continue with [data access](../docs/framework/data-access.md), [capability ports/adapters](../docs/patterns/capability-ports-and-adapters.md), [safe filtering](../docs/patterns/safe-filtering.md), and [repository-local transaction](../docs/patterns/repository-local-transaction.md).
