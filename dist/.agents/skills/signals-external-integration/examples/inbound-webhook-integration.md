# Example: inbound webhook integration

## Request

Receive Stripe payment notifications and apply them to the Signals payment workflow.

## Discover first

Identify the Web/API process conventions, raw-body access, payment process and state model, existing Stripe project, signature-verification mechanism, event identifier storage, duplicate policy, host composition, and tests. Confirm acknowledged HTTP behavior for invalid, duplicate, transiently failed, and permanently rejected events.

## Architecture plan

```text
External system: Stripe
Direction and trigger: Inbound signed webhook
Business capability: Process a payment notification
Core contract: IPaymentNotificationInterpreter over a Signals-owned raw envelope/result
Provider adapter: one dedicated <Application>.Integrations.Stripe project
Business Process: ProcessPaymentNotification
API exposure: PaymentWebhook ApiProcess -> Continue to Core process
Authentication: Stripe signature verification in adapter, invoked through the Core contract
Failure policy: explicit invalid-signature, unknown-event, duplicate, transient, and accepted outcomes
Reliability: decide event-id deduplication/acknowledgement/retry semantics before side effects
Tests: Web raw-body/header, signature vectors, adapter parsing/mapping, Core state effects, duplicate/replay, startup/architecture
```

## Flow

```text
Stripe
    -> PaymentWebhook API Process
    -> ProcessPaymentNotification Business Process
    -> IPaymentNotificationInterpreter
    <- Stripe adapter verifies and interprets
    -> Domain/application payment effects
```

Pass only a minimal Signals-owned envelope, such as raw bytes plus the selected signature value and safe request metadata; do not pass `HttpContext` or Stripe SDK types into Core. Return a provider-neutral interpreted event to Core. Keep event-type mapping, Stripe SDK/wire DTOs, signature details, and Stripe exceptions outward.

The API Process contains no payment business logic and never calls the concrete Stripe implementation. Apply the reliability design gate if duplicate delivery, acknowledgement after partial effects, or recovery requires a new inbox/ledger protocol.
