# Recruiter-ready project walkthrough

## 60-second project explanation

> I built Identity Lab, a mobile-friendly IAM and IT-support simulator that demonstrates identity lifecycle and role-based access control. The Python policy engine separates users, roles, and permissions; evaluates each request with deny-by-default behavior; and explains the reason behind an allow or deny. The web interface lets you manage fictional identities, review effective access, run access checks, and process a helpdesk access request. Actions write UTC audit events to a local JSON store. I added automated tests for the security-critical behavior and documented the threat model and limits. It is an educational prototype—not a production identity provider—and that boundary is part of the design.

## Resume bullets (edit to reflect your actual work)

- Designed and implemented a responsive IAM learning simulator in Python with a modular RBAC policy engine, role-based permission inheritance, account lifecycle controls, and explainable deny-by-default access decisions.
- Built a same-origin web interface for identity reviews, access simulations, and a simulated IT service-desk request/approval workflow, with local JSON persistence and UTC audit events.
- Added automated tests for positive and negative authorization paths, disabled identities, revocation, validation, and audit recording; documented architecture, threat assumptions, and production-readiness gaps.

Do not claim production-grade security, MFA, SSO, cloud integration, immutable logging, or real user authentication: those are not implemented.

## Demo flow for a portfolio video

1. Open the dashboard and explain the seeded fictional identities and safety banner.
2. Show `daniel.k` receiving `reports:read` through `people-analyst`.
3. Show the service-desk role failing to access `iam:roles:manage`.
4. Show `former.user` denied despite having a role because the account is disabled.
5. Create a sample identity, assign one role, and inspect effective permissions.
6. Create and approve a fictional helpdesk role request; point to the role assignment and audit event.
7. Close with the architecture and limitations. Explain what would be required before production use.

Always use fictional data in screenshots/video and avoid publishing local state files.
