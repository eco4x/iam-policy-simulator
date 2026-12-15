# Identity Lab — IAM & IT Service Desk Simulator

A responsive, hands-on cybersecurity learning lab for identity lifecycle, role-based access control (RBAC), access reviews, policy decisions, and basic IT support workflows. It is designed to be easy to run on a laptop or phone and credible to walk through in a portfolio interview.

> **Training only.** This is a local educational prototype, not an identity provider, production authorization service, or ITSM platform. It has no authentication and must not be exposed to an untrusted network. Use fictional data only.

![Identity Lab policy and access-control illustration](web/assets/identity-map.svg)

## What you can do

- Explore a dashboard with identity, role, account-status, and request metrics.
- Create fictional identities and manage their active/disabled status.
- Create roles, add permissions, assign/revoke roles, and review effective access.
- Evaluate access requests with a clear **allow/deny**, explanation, and matching role.
- Practice joiner/mover/leaver reasoning with built-in scenarios.
- Log a service-desk request, request a role, then approve or reject it in a simulated fulfilment workflow.
- Review timestamped audit events for identity changes, access checks, and ticket outcomes.
- Use the responsive interface on narrow/mobile screens.

## Quick start

Requires Python 3.10+. No third-party dependencies are needed.

```bash
python run.py
```

Open <http://localhost:8000>. For a hosted preview or remote browser, use the URL supplied by that environment. The first run seeds fictional sample identities, roles, and tickets. State changes persist to `.iam-data.json` in the project root; this file is ignored by Git.

Optional configuration:

```bash
PORT=8080 python run.py                     # change the listener port
IAM_SIMULATOR_DATA=/path/to/lab.json python run.py  # choose the local state file
```

Use **Audit trail → Reset demo data** to discard changes and reset the state. Do not commit the local data file or put real personal information in tickets.

## Try the lab

1. **Access simulator:** `daniel.k` → `reports:read` should be allowed through `people-analyst`.
2. Request `iam:roles:manage` as `amara.n`; it should be denied because `service-desk` does not grant it.
3. Try the **Leaver account** scenario. `former.user` remains denied because the account is disabled, even though it still has a role assignment.
4. **Identity directory:** create a fictional user, assign a narrow role, and inspect inherited permissions. Revoke a role and observe the audit evidence.
5. **IT service desk:** submit a fictional access request and approve it. Approval assigns the requested role and creates audit entries.
6. **Audit trail:** inspect the recorded actor, action, target, result, and UTC timestamp.

For a guided session, exercises, expected outcomes, and a rubric, see [Instructor guide](docs/INSTRUCTOR_GUIDE.md). For a concise recruiter walkthrough, see [Showcase notes](docs/SHOWCASE.md).

## Run automated tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

The core policy engine is independently testable in `src/iam_simulator/core.py`; the small web server uses only Python's standard library.

## Architecture

```text
Browser UI → same-origin Python HTTP API → IAMStore RBAC engine
                                      ├→ simulated support workflow
                                      └→ local versioned JSON snapshot
```

See [Architecture and security design notes](docs/ARCHITECTURE.md), the [threat model](docs/threat-model.md), and [baseline assessment](docs/baseline-assessment.md).

## Security model and important limits

The implemented policy model uses role-permission mappings, account status, explainable decisions, deny-by-default behavior, and local audit events. These are training controls, not a claim of standards certification or production security. The application does not authenticate operators, enforce decisions on real resources, provide MFA/SSO, or produce tamper-proof logs. It also lacks multi-user isolation, external audit storage, durable database transactions, and production approval controls. The HTTP listener binds to `0.0.0.0` for hosted preview compatibility; do not run it on an untrusted network.

Design choices are informed by the [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) (including deny-by-default and authorization checks on every request) and [NIST SP 800-207, Zero Trust Architecture](https://csrc.nist.gov/pubs/sp/800/207/final) (least-privilege, resource-focused decisions). This project demonstrates selected ideas; it is not a NIST or OWASP compliance implementation.

## Repository map

```text
src/iam_simulator/core.py       Testable RBAC and audit model
src/iam_simulator/webapp.py     Standard-library HTTP API, persistence, demo data
run.py                          Recommended application entry point
IAM PS CODE                     Compatibility launcher for the original filename
web/index.html                  Accessible dashboard and workflow screens
web/styles.css                  Responsive interface
web/app.js                      UI rendering and API interactions
web/assets/identity-map.svg     Original local IAM illustration
 tests/                         Automated unit and HTTP integration tests
 docs/                           Instructor, architecture, threat, and showcase notes
```

## Project status

Implemented and verified capabilities are listed above. A production identity service, cloud integrations, real authentication, MFA, ABAC, immutable logs, and secure multi-tenant deployment are explicitly out of scope. See [ROADMAP.md](ROADMAP.md) for responsible next steps.

## License

See [LICENSE](LICENSE).
