from app.currency_utils import format_paise, parse_paise, split_paise
from app.models import transfer_payload


def balances_for(expenses, members):
    """Net paise per member, in group order. Positive is owed, negative owes."""
    balances = {member: 0 for member in members}
    for expense in expenses:
        total = parse_paise(expense["amount"])
        participants = expense["participants"] or list(members)
        balances[expense["payer"]] += total
        for person, share in zip(participants, split_paise(total, len(participants))):
            balances[person] -= share
    return balances


def settle(expenses, members):
    """Pair debtors with creditors, both taken in group order."""
    balances = balances_for(expenses, members)
    debtors = [[name, -amount] for name, amount in balances.items() if amount < 0]
    creditors = [[name, amount] for name, amount in balances.items() if amount > 0]
    transfers = []
    while debtors and creditors:
        debtor, creditor = debtors[0], creditors[0]
        paid = min(debtor[1], creditor[1])
        transfers.append(transfer_payload(debtor[0], creditor[0], format_paise(paid)))
        debtor[1] -= paid
        creditor[1] -= paid
        if debtor[1] == 0:
            debtors.pop(0)
        if creditor[1] == 0:
            creditors.pop(0)
    return transfers
