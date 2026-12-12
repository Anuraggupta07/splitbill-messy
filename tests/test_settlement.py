def transfers(client, group_id):
    response = client.get(f"/groups/{group_id}/settlement")
    assert response.status_code == 200
    return response.json()["transfers"]


def test_friday_dinner_gives_leftover_rupee_to_first_name(client, make_group, add_expense):
    group_id = make_group()
    add_expense(group_id, payer="Asha", amount="100.00", participants=["Dev", "Rhea", "Asha"])
    assert transfers(client, group_id) == [
        {"from": "Dev", "to": "Asha", "amount": "34.00"},
        {"from": "Rhea", "to": "Asha", "amount": "33.00"},
    ]


def test_leftover_follows_the_expense_order_not_the_group_order(client, make_group, add_expense):
    group_id = make_group()
    add_expense(group_id, payer="Asha", amount="100.00", participants=["Rhea", "Dev", "Asha"])
    assert transfers(client, group_id) == [
        {"from": "Dev", "to": "Asha", "amount": "33.00"},
        {"from": "Rhea", "to": "Asha", "amount": "34.00"},
    ]


def test_omitted_participants_means_whole_group_in_group_order(client, make_group, add_expense):
    group_id = make_group()
    response = add_expense(group_id, payer="Asha", amount="100.00")
    assert response.status_code == 201
    assert response.json()["participants"] == ["Dev", "Rhea", "Asha"]
    assert transfers(client, group_id) == [
        {"from": "Dev", "to": "Asha", "amount": "34.00"},
        {"from": "Rhea", "to": "Asha", "amount": "33.00"},
    ]


def test_empty_participant_list_also_means_whole_group(client, make_group, add_expense):
    group_id = make_group()
    response = add_expense(group_id, payer="Asha", amount="100.00", participants=[])
    assert response.json()["participants"] == ["Dev", "Rhea", "Asha"]


def test_paying_only_for_yourself_creates_no_transfer(client, make_group, add_expense):
    group_id = make_group()
    add_expense(group_id, payer="Dev", amount="250.00", participants=["Dev"])
    assert transfers(client, group_id) == []


def test_new_group_has_no_transfers(client, make_group):
    assert transfers(client, make_group()) == []


def test_two_expenses_net_out(client, make_group, add_expense):
    group_id = make_group(["Asha", "Dev"])
    add_expense(group_id, payer="Asha", amount="100.00")
    add_expense(group_id, payer="Dev", amount="60.00")
    assert transfers(client, group_id) == [{"from": "Dev", "to": "Asha", "amount": "20.00"}]


def test_one_debtor_can_pay_two_creditors(client, make_group, add_expense):
    group_id = make_group(["Asha", "Dev", "Rhea"])
    add_expense(group_id, payer="Asha", amount="40.00", participants=["Asha", "Rhea"])
    add_expense(group_id, payer="Dev", amount="40.00", participants=["Dev", "Rhea"])
    assert transfers(client, group_id) == [
        {"from": "Rhea", "to": "Asha", "amount": "20.00"},
        {"from": "Rhea", "to": "Dev", "amount": "20.00"},
    ]


def test_amount_is_stored_with_two_decimals(make_group, add_expense):
    response = add_expense(make_group(), payer="Asha", amount="50")
    assert response.status_code == 201
    assert response.json()["amount"] == "50.00"


def test_apostrophe_names_are_stored_and_settled(client, make_group, add_expense):
    group_id = make_group(["O'Brien", "Asha"], name="Dev's birthday")
    group = client.get(f"/groups/{group_id}").json()
    assert group == {"id": group_id, "name": "Dev's birthday", "participants": ["O'Brien", "Asha"]}
    add_expense(group_id, payer="O'Brien", amount="10.00", description="Rhea's cake")
    assert transfers(client, group_id) == [{"from": "Asha", "to": "O'Brien", "amount": "5.00"}]


def test_names_are_stored_exactly_as_given(client, make_group):
    group_id = make_group(["Mary Jane", "D'Souza"], name="  Goa trip ")
    group = client.get(f"/groups/{group_id}").json()
    assert group["name"] == "  Goa trip "
    assert group["participants"] == ["Mary Jane", "D'Souza"]


def test_summary_lists_each_transfer(client, make_group, add_expense, monkeypatch):
    monkeypatch.setenv("SPLITBILL_CURRENCY", "INR")
    group_id = make_group()
    add_expense(group_id, payer="Asha", amount="100.00")
    summary = client.get(f"/groups/{group_id}/summary").json()["summary"]
    assert summary == "Friday dinner | Dev pays Asha INR 34.00 | Rhea pays Asha INR 33.00"


def test_summary_of_a_settled_group(client, make_group):
    summary = client.get(f"/groups/{make_group()}/summary").json()["summary"]
    assert summary == "Friday dinner is settled"
