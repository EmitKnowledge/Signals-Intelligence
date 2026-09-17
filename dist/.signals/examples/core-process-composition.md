# Curated example: Core process composition

This example shows result-aware orchestration. It deliberately leaves transaction and cross-system reliability choices explicit.

```csharp
public sealed class PlaceOrder
    : BusinessProcess<PlaceOrder.Command, MethodResult<OrderReceipt>>
{
    public sealed record Command(int BasketId, string OperationId);

    public override MethodResult<OrderReceipt> Auth(Command input) => Ok();

    public override MethodResult<OrderReceipt> Validate(Command input) =>
        BeginValidation()
            .Validate(new ValidBasketId(), input.BasketId)
            .Validate(new ValidOperationId(), input.OperationId)
            .ReturnResult();

    public override MethodResult<OrderReceipt> Handle(Command input)
    {
        var priced = Continue<PriceBasket>().With(input.BasketId);
        if (priced.IsFaulted) return Fail(priced);

        var created = Continue<CreateOrder>().With(
            new CreateOrder.Command(input.OperationId, priced.Result));
        if (created.IsFaulted) return Fail(created);

        return new MethodResult<OrderReceipt>(created.Result);
    }
}
```

## Required interpretation

- Each child is a named operation with a focused contract.
- Every required child result is checked immediately.
- A continuation chain does not create a transaction. `CreateOrder` must put its invariant-bearing local writes behind one repository transaction.
- An external notification or distributed continuation must be explicitly classified as required or best effort.
- If durable cross-boundary intent/retry is required, stop at the [reliability design gate](../docs/architecture/reliability-design-gate.md) unless the current repository already defines an approved protocol.

Continue with [Core business process](../docs/patterns/core-business-process.md), [process composition](../docs/patterns/process-composition.md), and [typed results/errors](../docs/patterns/typed-results-and-errors.md).
