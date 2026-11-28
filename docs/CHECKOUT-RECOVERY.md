# Checkout recovery: proposed acceptance contract

> Teaching scenario only. No checkout implementation, payment API, test sandbox or production evidence is included in this repository. These are proposed requirements and tests for a team adapting the scenario, not executed tests.

Companion: [Bug Bash Playbook](https://www.ludovicobesana.com/resources/bug-bash-playbook).

## Finding and decision

[Issue #1](https://github.com/ludovicobesana/bug-bash-demo/issues/1) captures the observation; [issue #2](https://github.com/ludovicobesana/bug-bash-demo/issues/2) demonstrates a triaged version with a decision record. They are two deliberate workshop fixtures for the same risk.

The decision in the example is to hold release until the payment state is explicit and duplicate submission has been verified. Backend idempotency is unconfirmed. The proposed protection is a combination of frontend state, backend guarantees, integration tests and telemetry.

## Proposed contract

- An interrupted request does not prove that the payment failed. Display an explicit pending or unknown state with a safe recovery action.
- Prevent a new logical payment attempt while the existing attempt is unresolved. Allow a safe retry of the same attempt when supported by the payment contract.
- Generate and persist a stable idempotency key per logical attempt. Enforce deduplication atomically server-side and coordinate with the payment provider's own idempotency semantics.
- Reconcile payment and order status on reload, navigation and webhook delivery. A new attempt is allowed only when the preceding attempt is known to be safely terminal.
- Announce status changes accessibly, support keyboard interaction and do not rely on colour alone.
- Record state transitions, correlation IDs and reconciliation outcomes without storing sensitive payment or personal data.

## Risk-based test matrix

| Layer | Scenario | Expected evidence |
| --- | --- | --- |
| Unit | Pending, unknown, succeeded and safely failed state transitions | Allowed transitions and recovery actions match the agreed state model |
| API/integration | Duplicate concurrent requests for the same logical attempt | One logical payment, consistent response/state; verify provider and ledger evidence |
| API/integration | Server accepts payment but client loses the response | Retry/reconciliation resolves the existing attempt without a second charge |
| API/integration | Duplicate or delayed webhook | Idempotent state updates; no duplicate order or payment |
| API/integration | Same idempotency key with conflicting parameters | Request rejected or handled according to the explicitly agreed API contract |
| E2E | Network interrupted after Pay, then refresh/back | Pending/unknown state restored; no unsafe new attempt |
| E2E | Rapid double click and concurrent tabs | No duplicate payment; consistent recovery |
| E2E | Confirmed failure followed by legitimate retry | New attempt permitted only under the agreed terminal-state rules |
| Accessibility | Keyboard, screen reader and mobile viewport | Status and recovery controls are perceivable and operable |
| Observability | Delayed reconciliation or duplicate attempt | Correlatable events and actionable monitoring without sensitive payloads |

## Definition of done for a real checkout

- Product and engineering agree on the payment-state contract and release decision.
- The implementation and integration checks demonstrate the at-most-one-charge invariant under concurrency and network failure.
- User-facing recovery, accessibility and legitimate retry are verified in a representative sandbox.
- Telemetry and alerting have an owner and a review date.
- Evidence is attached to the actual product issue and the decision record; outstanding risk is explicitly documented.

Do not mark a real payment defect resolved merely because a UI button is disabled or a demo issue is closed.
