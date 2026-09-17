# Curated example: HTTP adapter to Core

This framework-neutral slice illustrates the approved 4.x shape. Adapt result constructors and imports to the exact installed patch after applying the [version compatibility gate](../docs/architecture/signals-version-compatibility.md).

## Public adapter

```csharp
[SignalsAuthenticate]
[SignalsAuthorize(UserRole.Reader)]
[SignalsApi(HttpMethod = SignalsApiMethod.GET)]
public sealed class GetPatientDetailsEndpoint
    : ApiProcess<GetPatientDetailsDto, MethodResult<PatientDto>>
{
    public override MethodResult<PatientDto> Auth(GetPatientDetailsDto input) => Ok();

    public override MethodResult<PatientDto> Validate(GetPatientDetailsDto input) =>
        BeginValidation()
            .Validate(new NotNullEntity<GetPatientDetailsDto>(), input)
            .ReturnResult();

    public override MethodResult<PatientDto> Handle(GetPatientDetailsDto input)
    {
        var query = new GetPatientDetails.Query(input.Id);
        var child = Continue<GetPatientDetails>().With(query);
        if (child.IsFaulted) return Fail(child);

        return new MethodResult<PatientDto>(PatientDto.From(child.Result));
    }
}
```

The public DTO contains only client-owned input. Actor or tenant scope is derived from trusted host/process context and mapped into the Core request; it is never accepted as authoritative client input.

## Core use case

```csharp
[SignalsAuthenticate]
[SignalsAuthorize(UserRole.Reader)]
public sealed class GetPatientDetails
    : BusinessProcess<GetPatientDetails.Query, MethodResult<Patient>>
{
    public sealed record Query(int Id);

    [Import]
    public IPatientReader PatientReader { get; set; }

    public override MethodResult<Patient> Auth(Query input) => Ok();

    public override MethodResult<Patient> Validate(Query input) =>
        input.Id > 0 ? Ok() : BadRequest("patient-id-invalid");

    public override MethodResult<Patient> Handle(Query input)
    {
        var actor = Context.Authentication.GetCurrentUser<User>();
        return PatientReader.GetVisibleById(input.Id, actor.TenantId);
    }
}
```

The Core process owns request-aware authorization and the scoped use case. The repository port enforces mandatory scope. The exact not-found versus forbidden policy is a product contract and must not be guessed.

## What the example proves

- Web owns the public route, DTO, public security, sanitation/shape checks, and response projection.
- Core owns reusable business authorization and the use case.
- `Continue` preserves the logical flow; the child result is checked before payload access.
- Public, Core, and persistence models remain separate.

Continue with [explicit HTTP adapter](../docs/patterns/explicit-http-adapter.md), [API-to-Core continuation](../docs/patterns/api-to-core-continue.md), and [boundary security](../docs/patterns/duplicate-boundary-security.md).
