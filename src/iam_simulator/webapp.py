"""Dependency-free web API and server for the local IAM learning lab."""
from __future__ import annotations

import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from iam_simulator.core import IAMError, IAMStore

ROOT = Path(__file__).resolve().parents[2]
WEB_ROOT = ROOT / "web"
DATA_FILE = Path(os.environ.get("IAM_SIMULATOR_DATA", ROOT / ".iam-data.json")).expanduser()
LOCK = threading.RLock()
TICKETS: list[dict] = []


def seed_store() -> IAMStore:
    store = IAMStore()
    for name, permissions in {
        "service-desk": ["tickets:read", "tickets:resolve", "directory:read"],
        "people-analyst": ["reports:read", "directory:read"],
        "security-operator": ["audit:read", "directory:read", "iam:users:manage", "iam:roles:manage"],
    }.items():
        store.create_role(name, actor="demo-seed")
        for permission in permissions:
            store.grant_permission(name, permission, actor="demo-seed")
    for username, roles, active in [
        ("amara.n", ["service-desk"], True),
        ("daniel.k", ["people-analyst"], True),
        ("joel.m", ["service-desk", "people-analyst"], True),
        ("sarah.t", ["security-operator"], True),
        ("former.user", ["people-analyst"], False),
    ]:
        store.create_user(username, actor="demo-seed")
        for role in roles:
            store.assign_role(username, role, actor="demo-seed")
        if not active:
            store.set_user_active(username, False, actor="demo-seed")
    store.audit_log.clear()
    return store


def serialize(store: IAMStore) -> dict:
    return {
        "version": 1,
        "users": {name: {"roles": sorted(value["roles"]), "active": value["active"]}
                  for name, value in store.users.items()},
        "roles": {name: sorted(permissions) for name, permissions in store.roles.items()},
        "audit_log": store.audit_log[-500:],
        "tickets": TICKETS[-200:],
    }


def seed_tickets() -> list[dict]:
    return [
        {"id": "HD-1042", "requester": "amara.n", "category": "Account access",
         "subject": "Need report access for weekly service review", "details": "Read-only access to operational reports for the service review.",
         "requested_role": "people-analyst", "status": "pending", "created_at": "2026-12-15T09:20:00+00:00"},
        {"id": "HD-1041", "requester": "daniel.k", "category": "Account support",
         "subject": "Former contractor still appears disabled", "details": "Please confirm that the account remains blocked.",
         "requested_role": "", "status": "resolved", "created_at": "2026-12-14T14:10:00+00:00"},
    ]


def load_store() -> IAMStore:
    global TICKETS
    if not DATA_FILE.exists():
        TICKETS = seed_tickets()
        return seed_store()
    try:
        if DATA_FILE.stat().st_size > 2_000_000:
            raise ValueError("state file exceeds the 2 MB safety limit")
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if data.get("version") != 1 or not isinstance(data.get("users"), dict) or not isinstance(data.get("roles"), dict):
            raise ValueError("unsupported data schema")
        store = IAMStore()
        for role, permissions in data["roles"].items():
            if not isinstance(role, str) or not isinstance(permissions, list) or not all(isinstance(p, str) for p in permissions):
                raise ValueError("invalid role data")
            store.create_role(role)
            for permission in permissions:
                store.grant_permission(role, permission)
        for username, record in data["users"].items():
            if not isinstance(record, dict) or not isinstance(record.get("roles"), list) or not isinstance(record.get("active"), bool):
                raise ValueError("invalid user data")
            store.create_user(username)
            for role in record["roles"]:
                store.assign_role(username, role)
            if not record["active"]:
                store.set_user_active(username, False)
        audit = data.get("audit_log", [])
        event_fields = ("timestamp", "actor", "action", "target", "result")
        if not isinstance(audit, list) or not all(
            isinstance(event, dict) and all(isinstance(event.get(field), str) for field in event_fields)
            for event in audit
        ):
            raise ValueError("invalid audit data")
        store.audit_log = audit[-500:]
        tickets = data.get("tickets", [])
        ticket_fields = ("id", "requester", "category", "subject", "details", "requested_role", "status", "created_at")
        if not isinstance(tickets, list) or not all(
            isinstance(ticket, dict)
            and all(isinstance(ticket.get(field), str) for field in ticket_fields)
            and ticket["status"] in {"pending", "approved", "rejected", "resolved"}
            and ticket["requester"] in store.users
            and (not ticket["requested_role"] or ticket["requested_role"] in store.roles)
            for ticket in tickets
        ):
            raise ValueError("invalid ticket data")
        TICKETS = tickets[-200:]
        return store
    except (OSError, json.JSONDecodeError, TypeError, KeyError, ValueError, IAMError) as exc:
        raise RuntimeError(f"Could not safely load {DATA_FILE}: {exc}") from exc


STORE = load_store()


def persist() -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = DATA_FILE.with_suffix(DATA_FILE.suffix + ".tmp")
    tmp.write_text(json.dumps(serialize(STORE), indent=2), encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    tmp.replace(DATA_FILE)


def dashboard() -> dict:
    users = []
    for name, user in sorted(STORE.users.items()):
        users.append({"username": name, "active": user["active"], "roles": sorted(user["roles"]),
                      "effective_permissions": sorted({p for r in user["roles"] for p in STORE.roles.get(r, set())})})
    roles = [{"name": name, "permissions": sorted(perms),
              "member_count": sum(name in user["roles"] for user in STORE.users.values())}
             for name, perms in sorted(STORE.roles.items())]
    active = sum(user["active"] for user in STORE.users.values())
    pending = sum(ticket["status"] == "pending" for ticket in TICKETS)
    return {"users": users, "roles": roles, "tickets": sorted(TICKETS, key=lambda t: t["created_at"], reverse=True),
            "audit": list(reversed(STORE.audit_log[-100:])),
            "metrics": {"identities": len(users), "active": active, "roles": len(roles),
                        "pending_requests": pending, "denied_checks": sum(e["action"] == "access_check" and e["result"] == "denied" for e in STORE.audit_log)}}


class Handler(BaseHTTPRequestHandler):
    server_version = "IAMLearningLab/1.0"

    def log_message(self, fmt, *args):
        print("[http] " + fmt % args)

    def _send(self, status: int, payload, content_type="application/json; charset=utf-8"):
        if content_type.startswith("application/json"):
            body = json.dumps(payload, ensure_ascii=False).encode()
        else:
            body = payload
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'; object-src 'none'")
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length > 16_384:
            raise ValueError("Request body is too large")
        data = json.loads(self.rfile.read(length) or b"{}")
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")
        return data

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/state":
            with LOCK:
                return self._send(200, dashboard())
        if path == "/api/health":
            return self._send(200, {"status": "ok", "mode": "local educational simulator"})
        if path.startswith("/api/"):
            return self._send(404, {"error": "API route not found"})
        if path == "/docs/INSTRUCTOR_GUIDE.md":
            doc = ROOT / "docs" / "INSTRUCTOR_GUIDE.md"
            return self._send(200, doc.read_bytes(), "text/markdown; charset=utf-8")
        relative = "index.html" if path == "/" else unquote(path).lstrip("/")
        target = (WEB_ROOT / relative).resolve()
        if not target.is_relative_to(WEB_ROOT.resolve()) or not target.is_file():
            return self._send(404, b"Not found", "text/plain; charset=utf-8")
        mime = "text/html; charset=utf-8" if target.suffix == ".html" else "text/css; charset=utf-8" if target.suffix == ".css" else "application/javascript; charset=utf-8" if target.suffix == ".js" else "image/svg+xml" if target.suffix == ".svg" else "application/octet-stream"
        return self._send(200, target.read_bytes(), mime)

    def do_POST(self):
        global STORE, TICKETS
        try:
            data = self._body()
            path = urlparse(self.path).path
            with LOCK:
                if path == "/api/check":
                    result = STORE.explain_access(data.get("username", ""), data.get("permission", ""))
                    persist()
                    return self._send(200, result)
                if path == "/api/users":
                    name = data.get("username", "")
                    STORE.create_user(name)
                    persist()
                    return self._send(201, {"ok": True, "username": name.strip()})
                if path == "/api/roles":
                    name = data.get("name", "")
                    STORE.create_role(name)
                    persist()
                    return self._send(201, {"ok": True})
                if path.startswith("/api/users/") and path.endswith("/roles"):
                    username = unquote(path[len("/api/users/"):-len("/roles")].strip("/"))
                    STORE.assign_role(username, data.get("role", ""))
                    persist()
                    return self._send(200, {"ok": True})
                if path.startswith("/api/roles/") and path.endswith("/permissions"):
                    role = unquote(path[len("/api/roles/"):-len("/permissions")].strip("/"))
                    STORE.grant_permission(role, data.get("permission", ""))
                    persist()
                    return self._send(200, {"ok": True})
                if path == "/api/tickets":
                    requester = data.get("requester", "")
                    if requester not in STORE.users:
                        raise IAMError("Choose an existing requester identity")
                    category = str(data.get("category", "" )).strip()
                    subject = str(data.get("subject", "")).strip()
                    details = str(data.get("details", "")).strip()
                    requested_role = str(data.get("requested_role", "")).strip()
                    if not category or not subject or len(subject) > 120 or len(details) > 1000:
                        raise IAMError("Provide a category and a subject (up to 120 characters); details must be under 1,000 characters")
                    if requested_role and requested_role not in STORE.roles:
                        raise IAMError("Requested role does not exist")
                    import uuid
                    ticket = {"id": "HD-" + uuid.uuid4().hex[:6].upper(), "requester": requester,
                              "category": category, "subject": subject, "details": details,
                              "requested_role": requested_role, "status": "pending",
                              "created_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()}
                    TICKETS.append(ticket)
                    if len(TICKETS) > 200:
                        del TICKETS[:-200]
                    STORE._audit("helpdesk", "ticket_created", ticket["id"], "pending")
                    persist()
                    return self._send(201, ticket)
                if path == "/api/reset":
                    STORE = seed_store()
                    TICKETS = seed_tickets()
                    persist()
                    return self._send(200, {"ok": True})
                return self._send(404, {"error": "API route not found"})
        except (IAMError, ValueError, json.JSONDecodeError) as exc:
            return self._send(400, {"error": str(exc)})
        except OSError as exc:
            return self._send(500, {"error": f"Could not save local simulator data: {exc}"})

    def do_PATCH(self):
        try:
            data = self._body()
            path = urlparse(self.path).path
            with LOCK:
                if path.startswith("/api/users/") and path.endswith("/status"):
                    username = unquote(path[len("/api/users/"):-len("/status")].strip("/"))
                    STORE.set_user_active(username, data.get("active"), actor="helpdesk-operator")
                    persist()
                    return self._send(200, {"ok": True})
                if path.startswith("/api/tickets/"):
                    ticket_id = path.rsplit("/", 1)[-1]
                    ticket = next((t for t in TICKETS if t["id"] == ticket_id), None)
                    if not ticket:
                        raise IAMError("Ticket not found")
                    status = data.get("status")
                    if status not in {"approved", "rejected", "resolved"} or ticket["status"] != "pending":
                        raise IAMError("Only pending tickets can be approved, rejected, or resolved")
                    if status == "approved" and ticket["requested_role"]:
                        STORE.assign_role(ticket["requester"], ticket["requested_role"], actor="helpdesk-operator")
                    ticket["status"] = status
                    ticket["reviewed_by"] = "helpdesk-operator"
                    STORE._audit("helpdesk-operator", "ticket_" + status, ticket_id, "success")
                    persist()
                    return self._send(200, {"ok": True})
                return self._send(404, {"error": "API route not found"})
        except (IAMError, ValueError) as exc:
            return self._send(400, {"error": str(exc)})
        except OSError as exc:
            return self._send(500, {"error": f"Could not save local simulator data: {exc}"})

    def do_DELETE(self):
        try:
            data = self._body()
            path = urlparse(self.path).path
            with LOCK:
                if path.startswith("/api/users/") and path.endswith("/roles"):
                    username = unquote(path[len("/api/users/"):-len("/roles")].strip("/"))
                    STORE.revoke_role(username, data.get("role", ""))
                elif path.startswith("/api/roles/") and path.endswith("/permissions"):
                    role = unquote(path[len("/api/roles/"):-len("/permissions")].strip("/"))
                    STORE.revoke_permission(role, data.get("permission", ""))
                else:
                    return self._send(404, {"error": "API route not found"})
                persist()
                return self._send(200, {"ok": True})
        except (IAMError, ValueError) as exc:
            return self._send(400, {"error": str(exc)})
        except OSError as exc:
            return self._send(500, {"error": f"Could not save local simulator data: {exc}"})


def main():
    host = os.environ.get("IAM_HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", os.environ.get("IAM_PORT", "8000")))
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"IAM Learning Lab running at http://{host}:{port}")
    print(f"Local demo state: {DATA_FILE}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping simulator.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
