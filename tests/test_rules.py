import pytest

from app.exceptions import NotFound
from app.rules import expense_fields, expense_participants, group_fields, group_key, require_group

MEMBERS = ["Dev", "Rhea", "Asha"]


@pytest.mark.parametrize("raw", ["abc", "", None, "1.5"])
def test_group_key_that_is_not_a_number_is_not_found(raw):
    with pytest.raises(NotFound):
        group_key(raw)


def test_group_key_accepts_numbers():
    assert group_key("7") == 7


def test_require_group_refuses_a_missing_group():
    with pytest.raises(NotFound):
        require_group(None, 3)


def test_group_fields_keep_names_as_given():
    payload = {"name": "Dev's party", "participants": ["O'Brien", "Asha"]}
    assert group_fields(payload) == ("Dev's party", ["O'Brien", "Asha"])


def test_expense_fields_fill_in_the_whole_group():
    payload = {"payer": "Asha", "amount": "100", "description": None}
    assert expense_fields(payload, MEMBERS) == ("Asha", "100.00", "", MEMBERS)


@pytest.mark.parametrize("chosen", [None, []])
def test_no_participants_means_everyone_in_group_order(chosen):
    assert expense_participants(chosen, MEMBERS) == MEMBERS


def test_names_must_match_members_exactly():
    with pytest.raises(ValueError):
        expense_participants(["Dev "], MEMBERS)
