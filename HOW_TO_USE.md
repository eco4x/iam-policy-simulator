# Run Identity Lab

## Requirements

- Python 3.10 or later
- No package installation required

## Start

From the repository root:

```bash
python run.py
```

Open `http://localhost:8000` in a browser. On a phone, connect to the same trusted network and browse to the computer's LAN address and port, or use a hosted preview URL. **Do not expose this unauthenticated training server on an untrusted network.**

To use another port, run `PORT=8080 python run.py`. To use a separate data file, set `IAM_SIMULATOR_DATA` before launching. Default demo data is saved locally to `.iam-data.json` after the first change.

## Workflows

- **Overview:** view sample identities, account states, roles, and pending requests.
- **Identity directory:** create fictional users, enable/disable accounts, assign/revoke roles, inspect inherited permissions, and create roles.
- **Access simulator:** test a user-permission pair and read the allow/deny explanation. Try all three scenario cards.
- **IT service desk:** create a ticket with fictional details, then approve, reject, or resolve it.
- **Audit trail:** review simulated changes and access decisions. Reset the demo here.

## Reset or stop

Choose **Audit trail → Reset demo data** to discard the current local state. Stop the server with `Ctrl+C` in its terminal.

## Safety

Never enter real credentials, personal data, or production policy content. The app has no operator authentication, production enforcement, or tamper-proof logging. See [Architecture and security design notes](docs/ARCHITECTURE.md) and the [instructor guide](docs/INSTRUCTOR_GUIDE.md).
