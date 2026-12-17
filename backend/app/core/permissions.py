import enum
from typing import List

class UserRole(str, enum.Enum):
    CUSTOMER = "customer"
    SUPPORT = "support"
    ADMIN = "admin"

ADMIN_ROLES = {
    UserRole.ADMIN,
    "admin",
    "Administrator",
    "Lead Complaint Operations Officer",
}

SUPPORT_ROLES = {
    UserRole.SUPPORT,
    UserRole.ADMIN,
    "support",
    "admin",
    "Support Staff",
    "Administrator",
    "Lead Complaint Operations Officer",
}

def is_admin_role(role_val: str) -> bool:
    if not role_val:
        return False
    return role_val in ADMIN_ROLES or str(role_val).lower() in ["admin", "administrator"]

def is_support_role(role_val: str) -> bool:
    if not role_val:
        return False
    return role_val in SUPPORT_ROLES or str(role_val).lower() in ["support", "support staff", "admin", "administrator"]
