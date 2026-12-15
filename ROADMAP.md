# Identity Lab — Roadmap

## Current showcase release

- Responsive browser interface for desktop and phones.
- RBAC policy engine with deny-by-default decisions and clear explanations.
- Fictional identity lifecycle controls, role catalog, and effective-access review.
- Access simulation scenarios for leaver, least-privilege, and job-aligned access.
- Simulated IT support request, approval/rejection, and role fulfilment.
- Versioned local JSON persistence and a readable audit trail.
- Automated core and HTTP integration tests, instructor guide, threat notes, and portfolio walkthrough.

## Next learning milestones

1. Add policy and persistence property-based/fuzz testing.
2. Add a structured decision trace for multiple role matches and explicit policy conditions.
3. Add time-bounded access requests with simulated expiry and access recertification.
4. Add SCIM-style lifecycle event exercises using synthetic data.
5. Add a database-backed persistence adapter with schema migrations and concurrent-write tests.
6. Add optional export of sanitized events for a local SIEM exercise.

## Only after a new threat model

Consider authenticated operator identities, independently attributable approvals, an established web framework, database and deployment security, TLS, CSRF controls where applicable, monitoring, backups, accessibility testing, and external protected audit storage. These changes would still require a full security review; this project is not production-ready today.

## Quality rule

Do not advertise planned work as complete. Every new security property should have a documented threat it addresses, tests, and explicit limitations.
