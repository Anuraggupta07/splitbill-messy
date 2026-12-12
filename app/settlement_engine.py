"""Who pays whom, from the net of every expense (SPEC.md).

Walk the people who owe in group order and pay the people who are owed in group order. Each
transfer is the smaller of the two remaining amounts. No one both pays and receives.
"""

from app.currency_utils import format_paise
from app.ledger import net_balances
from app.models import transfer_payload


def _queues(balances):
    debtors = [[name, -amount] for name, amount in balances.items() if amount < 0]
    creditors = [[name, amount] for name, amount in balances.items() if amount > 0]
    return debtors, creditors


def _pay(debtors, creditors):
    """The first debtor pays the first creditor the smaller of the two remaining amounts."""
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
    debtors, creditors = _queues(net_balances(expenses, members))
    transfers = []
    while debtors and creditors:
        transfers.append(_pay(debtors, creditors))
    return transfers
