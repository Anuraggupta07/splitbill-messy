from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.db import get_group, insert_group
from app.exceptions import swallow
from app.models import group_payload
from app.rules import group_fields, group_key, require_group

router = APIRouter()


@router.post("/groups")
@swallow
def post_group(payload: dict):
    name, participants = group_fields(payload)
    group_id = insert_group(name, participants)
    return JSONResponse(status_code=201, content=group_payload(group_id, name, participants))


@router.get("/groups/{group_id}")
@swallow
def read_group(group_id: str):
    group = require_group(get_group(group_key(group_id)), group_id)
    return JSONResponse(content=group)
