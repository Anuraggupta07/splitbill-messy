from collections import Counter

import pytest

from app.ledger import leftover_winners, net_balances, split_expense

PEOPLE = ["Dev", "Rhea", "Asha"]


def expense(payer, amount, participants=None):
    return {"payer": payer, "amount": amount, "participants": participants or []}


@pytest.mark.parametrize(
    "total, shares",
    [
        (10000, [3400, 3300, 3300]),
        (20000, [6700, 6700, 6600]),
        (9900, [3300, 3300, 3300]),
        (10050, [3450, 3300, 3300]),
        (50, [50, 0, 0]),
    ],
)
def test_first_expense_gives_leftovers_to_the_earliest_names(total, shares):
    assert split_expense(total, PEOPLE, Counter()) == shares
    assert sum(shares) == total


def test_tally_counts_only_whole_leftover_rupees():
    tally = Counter()
    split_expense(10050, PEOPLE, tally)
    assert tally == Counter({"Dev": 1})


def test_next_leftover_goes_to_the_smallest_count():
    tally = Counter({"Dev": 1})
    assert split_expense(10000, PEOPLE, tally) == [3300, 3400, 3300]
    assert tally == Counter({"Dev": 1, "Rhea": 1})


def test_ties_go_to_the_earlier_name_on_this_expense():
    tally = Counter({"Dev": 1})
    assert leftover_winners(["Asha", "Rhea", "Dev"], tally, 2) == [0, 1]


def test_people_not_on_the_expense_are_skipped():
    tally = Counter({"Dev": 0, "Kabir": 0})
    assert split_expense(100, ["Rhea", "Asha"], tally) == [100, 0]
    assert tally["Kabir"] == 0


def test_balances_follow_group_order_and_net_to_zero():
    balances = net_balances([expense("Asha", "100.00", PEOPLE)], PEOPLE)
    assert list(balances) == PEOPLE
    assert balances == {"Dev": -3400, "Rhea": -3300, "Asha": 6700}
    assert sum(balances.values()) == 0


def test_omitted_participants_use_the_whole_group():
    assert net_balances([expense("Asha", "30.00")], PEOPLE) == {
        "Dev": -1000,
        "Rhea": -1000,
        "Asha": 2000,
    }


def test_balances_without_a_member_list_still_net():
    assert net_balances([expense("Asha", "10.00", ["Asha", "Dev"])]) == {
        "Asha": 500,
        "Dev": -500,
    }
