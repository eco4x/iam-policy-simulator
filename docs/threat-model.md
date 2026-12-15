# Threat model — Identity Lab

## Status and purpose

This threat model describes the current local educational prototype. It supports safe learning and honest portfolio communication; it is not a security certification, penetration test, or production deployment approval.

## System boundary

A responsive browser UI sends same-origin requests to a Python standard-library HTTP server. The server evaluates a local in-memory RBAC model, manages fictional support tickets, records audit events, and writes a versioned JSON snapshot to disk.

## Assets

- Fictional identity names, account state, role assignments, and permissions.
- Simulated access requests and helpdesk tickets.
- Local policy snapshots and audit records.
- Availability and integrity of the learning environment.

## Trust boundaries

- Browser input to HTTP handlers.
- HTTP API to authorization and support workflow logic.
- In-memory state to local JSON persistence.
- Operator to local filesystem and server process.

## Threat scenarios and current treatment

| Threat | Example | Current treatment / residual risk |
|---|---|---|
| Unauthorized permission | A user requests an unassigned permission | Server-side RBAC decision; deny-by-default; core and API tests. No real resource enforcement. |
| Stale identity | A former worker still has an assigned role | Account disablement blocks simulator access. No HR source, propagation, or SLA. |
| Privilege creep | An identity accumulates unnecessary role assignments | Effective permissions are visible; roles can be revoked. No scheduled certification or automated anomaly detection. |
| Malformed request input | Empty/oversized fields or unknown user | Required-field checks, bounded input length and API body limit. More comprehensive schemas/fuzz tests are future work. |
| Stored script injection | Ticket text contains markup | UI inserts escaped text; CSP blocks inline scripts. No dedicated browser security test suite. |
| Tampered persistence | Local file is edited to grant access or change evidence | JSON schema checks and atomic replacement reduce accidental corruption; a local file owner can still modify it. No encryption or integrity authentication. |
| Unauthorized helpdesk action | Someone approves their own request | No authenticated operator identity, independence, or separation-of-duties; approval is explicitly fictional. |
| Network exposure | Another party accesses the unauthenticated service | Server binds all interfaces for hosted preview compatibility. No login/TLS/rate limit; must not be exposed to untrusted networks. |
| Lost or concurrent writes | Process failure or parallel requests overwrite state | Atomic file replacement reduces partial snapshots; no database transaction, lock across processes, backup, or recovery design. |
| Misleading audit evidence | Event labels are treated as verified attribution | Events include actor/action/target/result/time but actor labels are simulated and log is mutable. |

## Security assumptions

- The operator has access to a trusted machine and its project directory.
- Demo content is fictional; no secrets or personal data are entered.
- Only one trusted operator uses the simulator at a time.
- The system is not used to protect or authorize access to real resources.

## Explicitly out of scope

Authentication and federation, MFA, production SSO, ABAC, privileged session management, multi-tenancy, regulatory compliance, resilient deployment, availability targets, immutable logging, real ITSM integrations, and production data handling.

## Review and next steps

Before a real deployment, replace the demo server/storage/workflow and produce a new threat model. Consider authenticated identities, server-side authorization for every protected operation, an independently attributable approval chain, robust schema validation and database transactions, secure transport, monitoring, external protected audit collection, backup/recovery, dependency and application security testing, privacy/retention controls, and operational ownership.
