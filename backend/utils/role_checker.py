from fastapi import HTTPException

def verify_role(current_user: dict, allowed_roles: list):
    """
    Check if current_user's role is allowed
    Raise HTTP 403 if not allowed
    """
    if current_user["role"] not in allowed_roles:
        raise HTTPException(status_code=403, detail="Not authorized for this action")
