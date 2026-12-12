from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.currency_utils import format_paise, parse_paise
from app.db import get_group, insert_expense, list_expenses
from app.exceptions import NotFound, swallow
from app.models import expense_payload
from app.notifications import format_summary
from app.settlement_engine import settle

router = APIRouter()


def _existing_group(group_id):
    group = get_group(group_id)
    if group is None:
        raise NotFound(group_id)
    return group


def _member_name(value, members, field):
    if not isinstance(value, str) or value.strip() not in members:
        raise ValueError(field)
    return value.strip()


def _participants(chosen, members):
    """Omitted or empty participants means the whole group, in the group's order."""
    if chosen is None or chosen == []:
        return list(members)
    if not isinstance(chosen, list):
        raise ValueError("participants")
    cleaned = [_member_name(person, members, "participant") for person in chosen]
    if len(set(cleaned)) != len(cleaned):
        raise ValueError("participant")
    return cleaned


def _check_expense(payload, members):
    payer = _member_name(payload.get("payer"), members, "payer")
    amount = format_paise(parse_paise(payload.get("amount")))
    description = payload.get("description") or ""
    if not isinstance(description, str):
        raise ValueError("description")
    return payer, amount, description.strip(), _participants(payload.get("participants"), members)


@router.post("/groups/{group_id}/expenses")
@swallow
def post_expense(group_id: int, payload: dict):
    group = _existing_group(group_id)
    payer, amount, description, participants = _check_expense(payload, group["participants"])
    expense_id = insert_expense(group_id, payer, amount, description, participants)
    return JSONResponse(
        status_code=201,
        content=expense_payload(expense_id, payer, amount, description, participants),
    )


@router.get("/groups/{group_id}/settlement")
@swallow
def read_settlement(group_id: int):
    group = _existing_group(group_id)
    expenses = list_expenses(group_id)
    return JSONResponse(content={"transfers": settle(expenses, group["participants"])})


@router.get("/groups/{group_id}/summary")
@swallow
def read_summary(group_id: int):
    group = _existing_group(group_id)
    transfers = settle(list_expenses(group_id), group["participants"])
    return JSONResponse(content={"summary": format_summary(group["name"], transfers)})
