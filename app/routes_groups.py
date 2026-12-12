from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.db import get_group, insert_group
from app.exceptions import NotFound, swallow
from app.models import group_payload

router = APIRouter()


def _non_blank(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(field)
    return value.strip()


def _require_name(payload):
    name = _non_blank(payload.get("name"), "name")
    people = payload.get("participants")
    if not isinstance(people, list) or not people:
        raise ValueError("participants")
    cleaned = [_non_blank(person, "participant") for person in people]
    if len(set(cleaned)) != len(cleaned):
        raise ValueError("participant")
    return name, cleaned


@router.post("/groups")
@swallow
def post_group(payload: dict):
    name, participants = _require_name(payload)
    group_id = insert_group(name, participants)
    return JSONResponse(status_code=201, content=group_payload(group_id, name, participants))


@router.get("/groups/{group_id}")
@swallow
def read_group(group_id: int):
    group = get_group(group_id)
    if group is None:
        raise NotFound(group_id)
    return JSONResponse(content=group)
