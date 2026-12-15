# Instructor guide: Identity Lab

## Learning outcomes

By the end of a 30–45 minute lab, learners should be able to:

1. Explain how role-based access control maps job functions to permission bundles.
2. Evaluate an access request using identity status, assigned roles, and the requested permission.
3. Apply deny-by-default and least-privilege reasoning to both positive and negative decisions.
4. Demonstrate a basic joiner/mover/leaver lifecycle and distinguish disabled from deleted identities.
5. Work a service-desk request through review, approval or rejection, and evidence capture.
6. Read an audit event and state what it does — and does not — prove.

## Start the lab

From the repository root, run `python run.py`, then open `http://localhost:8000` (or the provided preview URL). The application uses Python's standard library; there are no third-party runtime packages. The first run seeds fictional users, roles, and example helpdesk requests. Data changes are written to `.iam-data.json` in the project root by default.

To select another data file, set `IAM_SIMULATOR_DATA` to its path. To use another port, set `PORT` (or `IAM_PORT`). To reset, choose **Audit trail → Reset demo data**. Reset deletes the saved simulator state and starts the seed identities again. Do not put real identities or secrets in this lab.

## Suggested 35-minute walkthrough

### 1. Orient to the environment (5 min)

Point out the persistent demo banner, overview metrics, and the training-only safety note. Ask learners which systems in a real organisation would be authoritative for identity and employment status. The simulator is not one of them.

### 2. Read an allow and a deny (8 min)

In **Access simulator**, run `daniel.k` → `reports:read`, then `daniel.k` → `tickets:resolve` (choose a permission from the dropdown; if this specific seed lacks it, choose `audit:read`). Ask:

- Which role supplied the grant?
- Why is a missing permission denied?
- Does a successful simulator decision authenticate the person? (No.)
- Is this enough to authorize a real resource operation? (No; enforcement is simulated.)

Use **Try these scenarios** to test the disabled leaver and privilege boundary. Learners should distinguish *an account exists* from *an account is enabled*.

### 3. Joiner, mover, leaver (7 min)

Create a fictional identity, assign the narrowest role that suits its fictional task, and review effective permissions. Remove an unnecessary role. Disable an identity and repeat a check. Discuss why deprovisioning should be driven by a trusted HR/offboarding event, timely, reviewed, and propagated to connected systems.

### 4. Service desk request (8 min)

Create an access ticket for a demo identity with a short, fictional business reason and a role request. Review it, then approve it. Confirm role assignment and audit evidence. Reset the environment after the exercise. Discuss what a real workflow needs: verified requester, manager/data-owner approval, segregation of duties, expiry where appropriate, notification, and evidence retention.

### 5. Review evidence and limitations (7 min)

Inspect **Audit trail**. Identify the actor, action, target, timestamp, and result. Discuss how local file modification could alter this log. Ask learners to propose controls for production: authenticated operators, server-side authorization, append-only external collection, integrity protection, time synchronization, retention, monitoring, and privacy controls.

## Scenario cards and expected reasoning

| Scenario | Expected outcome | Discussion |
|---|---|---|
| `former.user` asks for `reports:read` | Deny | Account is disabled. A role assignment does not override account status. |
| `amara.n` asks for `iam:roles:manage` | Deny | Service desk role lacks IAM role-administration permission. |
| `daniel.k` asks for `reports:read` | Allow | The people-analyst role includes the requested permission. |
| Unknown identity or unassigned permission | Deny | No matching explicit grant; fail closed. |

## Assessment rubric

- **Access model (0–2):** accurately describes user → role → permission.
- **Decision analysis (0–2):** uses account state and matched role; explains deny-by-default.
- **Lifecycle (0–2):** demonstrates a scoped grant, revoke, and disable action.
- **Support operations (0–2):** records a useful fictional request and explains approval boundaries.
- **Evidence and critique (0–2):** interprets audit records and identifies prototype limitations.

## Facilitator safety note

This is a single-process demonstration with no authentication, no real approval identity, no MFA, no production integrations, no tamper-proof audit, and no tenant isolation. It is intentionally designed for fictional, local learning data. Do not expose it as a public service, connect it to real accounts, or treat its decision as an authorization enforcement point.
