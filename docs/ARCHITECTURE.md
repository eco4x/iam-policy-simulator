# Architecture and security design notes

## System context

Identity Lab is a local, single-operator training application. A lightweight browser UI talks to a Python standard-library HTTP server over same-origin JSON endpoints. The server calls the testable `IAMStore` policy engine. State is serialized to a versioned JSON file using write-to-temp and atomic replacement. The browser is presentation only; the access decision is computed in Python.

```text
Browser UI (responsive, same-origin)
        │ JSON requests
        ▼
HTTP handler (input validation, error mapping)
        ├── IAMStore (RBAC decision and audit events)
        ├── Helpdesk ticket workflow (simulated approval)
        └── Local JSON snapshot (.iam-data.json)
```

## Implemented security properties

- **Deny by default:** an unknown identity, disabled identity, or missing permission grant is denied.
- **RBAC:** users receive roles; roles contain permissions; effective access is derived from role assignments.
- **Least-privilege visibility:** the directory displays effective permissions so role assignments can be reviewed.
- **Lifecycle actions:** users can be created, enabled/disabled, and have roles assigned or revoked.
- **Decision explanation:** each access check gives an allow/deny result, reason, and matching role where applicable.
- **Audit evidence:** state-changing operations, access checks, and support-ticket outcomes are recorded with UTC timestamps, actor, action, target, and result.
- **Safer local persistence:** JSON is parsed and schema checked before use; writes use a temporary file and atomic replacement; the data file is set to owner-only permissions where the platform supports it.
- **Web hardening basics:** request-body size limit, same-origin API, JSON serialization, output escaping in the UI, content-type sniffing protection, a restrictive content security policy, and path containment for static assets.
- **Usability:** responsive layouts, touch-friendly controls, semantic forms, keyboard-focus states, labels, reduced-motion support, and a small-screen directory scroll hint.

## Explicitly not implemented

This is not an identity provider, policy enforcement point, production ITSM, or secure multi-user web application. It does not authenticate users or helpdesk operators; implement MFA, SSO, SCIM, ABAC, explicit deny policies, role hierarchy, approval separation of duties, ticket SLAs, expiry/JIT access, resource-level enforcement, encryption-at-rest, tamper evidence, backups, concurrency-safe database transactions, alerting, or privacy/retention policy. Actor labels in the audit trail are demonstration labels, not verified identities.

## Threat boundaries and assumptions

- The operator controls the local machine and the project directory.
- All stored users, roles, tickets, and audit records are fictional.
- The HTTP listener binds to all interfaces for hosted preview compatibility. There is no authentication. Do not expose it to an untrusted network or deploy it publicly.
- Someone with access to the local JSON file or process can alter the state and audit log.
- This simulator demonstrates policy reasoning; it does not protect any downstream resource.

## Suggested hardening before any real service

Use a mature web framework and supported database; add authenticated accounts, server-side permission checks on every protected operation, CSRF protections if cookie sessions are introduced, strict schemas and migrations, transaction boundaries and concurrent-write handling, independent approval identities and separation of duties, controlled secrets and TLS, external append-only audit collection, backups/restore testing, rate limiting, monitoring, dependency scanning, and a deployment threat model. A real IAM system also needs governance, account proofing, lifecycle integrations, and organizational policy.
