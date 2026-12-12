"""Post each expense into one running ledger and net the balances.

SPEC.md: split each expense into whole rupees. Leftover rupees go, one each, to the participants
who have received the fewest leftover rupees on earlier expenses in the group; ties go to the
earlier name on this expense. Anything under ₹1 stays with the expense's first name and does not
count as a leftover rupee.
"""

from collections import Counter

from app.currency_utils import PAISE_PER_RUPEE, parse_paise


def leftover_winners(participants, tally, count):
    """Positions of the count participants with the fewest leftovers; ties to the earlier name."""
    ranked = sorted(range(len(participants)), key=lambda index: (tally[participants[index]], index))
    return ranked[:count]


def split_expense(total, participants, tally):
    """Each participant's share in paise. Updates tally with the leftover rupees handed out."""
    rupees, dust = divmod(total, PAISE_PER_RUPEE)
    base, extra = divmod(rupees, len(participants))
    shares = [base * PAISE_PER_RUPEE] * len(participants)
    for index in leftover_winners(participants, tally, extra):
        shares[index] += PAISE_PER_RUPEE
        tally[participants[index]] += 1
    shares[0] += dust
    return shares


def net_balances(expenses, members=()):
    """Net paise per person, in group order, from the expenses in the order they were recorded.

    Positive is owed, negative owes. The payer is owed the full amount, then owes their own share.
    """
    balances = dict.fromkeys(members, 0)
    tally = Counter()
    for expense in expenses:
        total = parse_paise(expense["amount"])
        participants = list(expense["participants"] or members)
        balances[expense["payer"]] = balances.get(expense["payer"], 0) + total
        shares = split_expense(total, participants, tally)
        for person, share in zip(participants, shares, strict=True):
            balances[person] = balances.get(person, 0) - share
    return balances
