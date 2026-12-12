"""Who pays whom. SPEC.md: split into whole rupees, leftover rupees to earlier names."""

from app.currency_utils import format_paise, parse_paise, split_paise
from app.models import transfer_payload


def balances_for(expenses, members):
    """Net paise per member, in group order. Positive is owed, negative owes.

    The payer is owed the full amount, then owes their own share like everyone else.
    """
    balances = {member: 0 for member in members}
    for expense in expenses:
        total = parse_paise(expense["amount"])
        participants = expense["participants"] or list(members)
        balances[expense["payer"]] += total
        shares = split_paise(total, len(participants))
        for person, share in zip(participants, shares, strict=True):
            balances[person] -= share
    return balances


def _queues(balances):
    debtors = [[name, -amount] for name, amount in balances.items() if amount < 0]
    creditors = [[name, amount] for name, amount in balances.items() if amount > 0]
    return debtors, creditors


def _pay(debtors, creditors):
    """The first debtor pays the first creditor as much as both allow."""
    debtor, creditor = debtors[0], creditors[0]
    paid = min(debtor[1], creditor[1])
    debtor[1] -= paid
    creditor[1] -= paid
    for queue in (debtors, creditors):
        if queue[0][1] == 0:
            queue.pop(0)
    return transfer_payload(debtor[0], creditor[0], format_paise(paid))


def settle(expenses, members):
    """Transfers that settle the group, debtors and creditors taken in group order."""
    debtors, creditors = _queues(balances_for(expenses, members))
    transfers = []
    while debtors and creditors:
        transfers.append(_pay(debtors, creditors))
    return transfers
