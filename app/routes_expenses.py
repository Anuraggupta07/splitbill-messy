from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.db import get_group, insert_expense, list_expenses
from app.exceptions import swallow
from app.models import expense_payload
from app.notifications import format_summary
from app.rules import expense_fields, group_key, require_group
from app.settlement_engine import settle

router = APIRouter()


def _load(group_id):
    key = group_key(group_id)
    return key, require_group(get_group(key), group_id)


@router.post("/groups/{group_id}/expenses")
@swallow
def post_expense(group_id: str, payload: dict):
    key, group = _load(group_id)
    payer, amount, description, participants = expense_fields(payload, group["participants"])
    expense_id = insert_expense(key, payer, amount, description, participants)
    content = expense_payload(expense_id, payer, amount, description, participants)
    return JSONResponse(status_code=201, content=content)


@router.get("/groups/{group_id}/settlement")
@swallow
def read_settlement(group_id: str):
    key, group = _load(group_id)
    return JSONResponse(content={"transfers": settle(list_expenses(key), group["participants"])})


@router.get("/groups/{group_id}/summary")
@swallow
def read_summary(group_id: str):
    key, group = _load(group_id)
    transfers = settle(list_expenses(key), group["participants"])
    return JSONResponse(content={"summary": format_summary(group["name"], transfers)})
