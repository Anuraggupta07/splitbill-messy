import pytest

from app.exceptions import swallow

REFUSED = (400, 422)


@pytest.mark.parametrize(
    "method, path",
    [
        ("get", "/groups/999"),
        ("get", "/groups/999/settlement"),
        ("get", "/groups/999/summary"),
        ("get", "/groups/abc"),
        ("get", "/groups/abc/settlement"),
        ("get", "/groups/abc/summary"),
    ],
)
def test_missing_group_is_404(client, method, path):
    assert getattr(client, method)(path).status_code == 404


@pytest.mark.parametrize("group_id", ["999", "abc"])
def test_expense_for_missing_group_is_404(client, group_id):
    body = {"payer": "Asha", "amount": "10.00"}
    response = client.post(f"/groups/{group_id}/expenses", json=body)
    assert response.status_code == 404


@pytest.mark.parametrize(
    "amount",
    ["abc", "", "-5.00", "0", "0.00", "1.001", "nan", "inf", "1e999999999"]
    + [None, True, [], {"v": 1}],
)
def test_bad_amount_is_refused(make_group, add_expense, amount):
    response = add_expense(make_group(), payer="Asha", amount=amount)
    assert response.status_code in REFUSED


def test_payer_outside_the_group_is_refused(make_group, add_expense):
    response = add_expense(make_group(), payer="Zoe", amount="10.00")
    assert response.status_code in REFUSED


@pytest.mark.parametrize("payer", ["", "   ", None, 7])
def test_blank_or_missing_payer_is_refused(make_group, add_expense, payer):
    response = add_expense(make_group(), payer=payer, amount="10.00")
    assert response.status_code in REFUSED


@pytest.mark.parametrize(
    "participants",
    [["Dev", "Zoe"], ["Dev", ""], ["Dev", "Dev"], ["Dev", 3], "Dev"],
)
def test_bad_expense_participants_are_refused(make_group, add_expense, participants):
    response = add_expense(make_group(), payer="Asha", amount="10.00", participants=participants)
    assert response.status_code in REFUSED


def test_non_text_description_is_refused(make_group, add_expense):
    response = add_expense(make_group(), payer="Asha", amount="10.00", description=5)
    assert response.status_code in REFUSED


@pytest.mark.parametrize(
    "body",
    [
        {"name": "", "participants": ["Asha"]},
        {"name": "   ", "participants": ["Asha"]},
        {"participants": ["Asha"]},
        {"name": "Trip", "participants": ["Asha", ""]},
        {"name": "Trip", "participants": ["Asha", "  "]},
        {"name": "Trip", "participants": ["Asha", None]},
        {"name": "Trip", "participants": ["Asha", "Asha"]},
        {"name": "Trip", "participants": []},
        {"name": "Trip"},
    ],
)
def test_bad_group_is_refused(client, body):
    assert client.post("/groups", json=body).status_code in REFUSED


def test_body_that_is_not_an_object_is_refused(client):
    assert client.post("/groups", json=["Asha"]).status_code in REFUSED


def test_unexpected_crash_is_500():
    @swallow
    def broken():
        raise RuntimeError("boom")

    assert broken().status_code == 500
