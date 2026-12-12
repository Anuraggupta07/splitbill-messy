"""The SplitBill contract from SPEC.md, written as plain checks.

SPEC.md is the source of truth. Each check either returns clean values or
raises: ValueError for input the spec refuses (400 or 422), NotFound for a
group that does not exist (404). Routes call these checks and stay thin.
"""

from app.currency_utils import format_paise, parse_paise
from app.exceptions import NotFound


def group_key(raw_id):
    """A group id that is not a whole number names no group: 404."""
    try:
        return int(raw_id)
    except (TypeError, ValueError) as error:
        raise NotFound(raw_id) from error


def require_group(group, group_id):
    """A missing group is 404."""
    if group is None:
        raise NotFound(group_id)
    return group


def require_name(value, field):
    """A blank name is refused. Names are stored as given, apostrophes included."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(field)
    return value


def require_member(value, members, field):
    """A person who is not in the group is refused."""
    if not isinstance(value, str) or value not in members:
        raise ValueError(field)
    return value


def require_unique(names, field):
    """A person is listed at most once."""
    if len(set(names)) != len(names):
        raise ValueError(field)
    return names


def group_fields(payload):
    """POST /groups: a non-blank name and a non-empty list of distinct, non-blank people."""
    name = require_name(payload.get("name"), "name")
    people = payload.get("participants")
    if not isinstance(people, list) or not people:
        raise ValueError("participants")
    cleaned = [require_name(person, "participant") for person in people]
    return name, require_unique(cleaned, "participant")


def expense_participants(chosen, members):
    """Omitted participants means the whole group, in the group's order."""
    if chosen is None or chosen == []:
        return list(members)
    if not isinstance(chosen, list):
        raise ValueError("participants")
    cleaned = [require_member(person, members, "participant") for person in chosen]
    return require_unique(cleaned, "participant")


def expense_fields(payload, members):
    """POST /groups/{id}/expenses: a member pays a positive rupee amount."""
    payer = require_member(payload.get("payer"), members, "payer")
    amount = format_paise(parse_paise(payload.get("amount")))
    description = payload.get("description") or ""
    if not isinstance(description, str):
        raise ValueError("description")
    return payer, amount, description, expense_participants(payload.get("participants"), members)
