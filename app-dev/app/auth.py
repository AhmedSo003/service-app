from functools import wraps
from flask import request, abort

def get_current_user():
    email = request.headers.get("X-Pomerium-Claim-Email", "").strip()
    raw_groups = request.headers.get("X-Pomerium-Claim-Groups", "").strip()

    groups = []
    if raw_groups:
        groups = [g.strip() for g in raw_groups.split(",") if g.strip()]

    return {
        "email": email,
        "groups": groups,
        "is_authenticated": bool(email),
    }

def has_group(user, *allowed_groups):
    return any(group in user["groups"] for group in allowed_groups)

def require_groups(*allowed_groups):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user["is_authenticated"]:
                abort(401)
            if not has_group(user, *allowed_groups):
                abort(403)
            return view_func(*args, **kwargs)
        return wrapper
    return decorator
