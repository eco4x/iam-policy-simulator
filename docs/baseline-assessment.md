# Baseline assessment and implementation update

## Initial baseline

The original `IAM PS CODE` script was a single-file interactive Python program with global dictionaries and basic JSON save/load. It supported creating users/roles, adding permissions, role assignment, access checks, and listing. It did not include account status, revocation actions, structured tests, decision explanations, a browser UI, or safe persistence validation. This was a source-level review of the repository's original prototype, not a penetration test.

## Improvements implemented

| Finding | Current implementation | Evidence |
|---|---|---|
| Core logic coupled to CLI input/output | Extracted reusable `IAMStore` in `src/iam_simulator/core.py` | Unit tests exercise it without UI |
| Basic RBAC had little explanation | Access evaluation returns decision, reason, and matched role | Access simulator and core/API tests |
| Stale accounts could not be represented | Account enable/disable state; disabled users are denied | Directory and disabled-user tests |
| No access revocation operations | Role and permission revoke operations | Directory actions and core tests |
| No support workflow | Simulated ticket creation and approval/rejection/fulfilment | HTTP integration tests and instructor guide |
| Persistence trusted file contents | Versioned JSON loader validates key data shapes and fails closed; atomic replacement | Snapshot round-trip test |
| No audit events | UTC action/decision events in local state | Audit view and tests |
| CLI was not mobile-friendly | Responsive browser UI with small-screen layouts | Manual responsive review; browser automation is a future enhancement |
| No learning pathway | Added instructor exercises, architecture notes, threat model, and recruiter story | `docs/` |

## Remaining material risks

No operator authentication or session management, no protected resource enforcement, no real approval identity or separation of duties, no secure deployment controls, no transaction/concurrency guarantees across processes, no encrypted or immutable audit storage, and no production identity integrations. The local server binds to all interfaces for hosted preview support and must not be exposed to untrusted networks.

## Assessment limitations

The automated tests verify selected behaviors. They are not a penetration test, comprehensive code audit, accessibility audit, browser compatibility certification, or assessment of a deployed service. The simulator is for controlled learning with fictional data only.
