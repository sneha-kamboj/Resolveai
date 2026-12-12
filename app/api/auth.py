"""

Purpose
-------
Prove who is calling the API before any order data is touched.
The ownership check in tools.py is the second wall; this token
check is the first.

How JWT works here
------------------
create_token() builds a signed token carrying three claims:
- sub: the customer id
- role: "customer" or "admin"
- exp: expiry time

The token is signed with a secret that lives in the .env file,
never in code. verify_token() checks the signature and expiry.
A tampered or expired token returns None.

Roles
-----
- customer: can act only on their own orders (ownership check
  in tools.py enforces this).
- admin: can view any ticket (used later by the dashboard).

Interview points
----------------
- Authentication = who are you. Authorization = what may you do.
  The token proves the first; the role decides the second.
- A JWT is signed, not encrypted. Anyone can read its claims,
  so never put a password or secret inside it.
- 401 means "no valid token". 403 means "valid token, but your
  role does not allow this".
"""

import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv

load_dotenv()

SECRET = os.environ.get("AUTH_SECRET", "dev-secret-change-me")
ALGORITHM = "HS256"
ROLES = {"customer", "admin"}


def create_token(customer_id, role="customer", expires_minutes=60):
    """Create a signed JWT for a customer or admin."""
    if role not in ROLES:
        raise ValueError(f"Unknown role: {role}")
    payload = {
        "sub": str(customer_id),
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=expires_minutes),
    }
    return jwt.encode(payload, SECRET, algorithm=ALGORITHM)


def verify_token(token):
    """Return the payload dict, or None if invalid or expired."""
    try:
        return jwt.decode(token, SECRET, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        return None


def has_role(payload, required):
    """Admin passes every check; customer passes only customer checks."""
    if payload is None:
        return False
    if payload.get("role") == "admin":
        return True
    return payload.get("role") == required


if __name__ == "__main__":
    token = create_token(1, role="customer")
    print("customer token:", token[:40] + "...")
    print("verify customer:", verify_token(token))

    admin_token = create_token(0, role="admin")
    print("verify admin:", verify_token(admin_token))
    print("admin can do admin work:", has_role(verify_token(admin_token), "admin"))
    print("customer can do admin work:", has_role(verify_token(token), "admin"))

    print("tampered token:", verify_token(token + "x"))

    expired = create_token(1, expires_minutes=-1)
    print("expired token:", verify_token(expired))
