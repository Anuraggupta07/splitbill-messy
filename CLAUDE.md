# SplitBill rules for Claude Code

SPEC.md is the contract and the only source of truth. Never edit SPEC.md. When code and SPEC.md
disagree, the code is wrong.

## Where the logic lives

- `app/rules.py`: every SPEC.md rule as a check. ValueError means refuse (422), NotFound means 404.
- `app/currency_utils.py`: money in whole paise. Split into whole rupees; each leftover ₹1 goes to
  the next earlier name in the expense.
- `app/settlement_engine.py`: balances and transfers, debtors and creditors in group order.
- `app/db.py`: SQLite with `?` parameters only. Never build SQL by pasting text (`O'Brien`).
- Routes (`app/routes_*.py`) stay thin: load, call a rule, store, respond. No logic in routes.
- `app/exceptions.py`: NotFound is 404, ValueError is 422, anything else is 500. A bad amount, an
  unknown person or a blank name must never be 500.

## The score

- Contract (30): the hidden checks follow SPEC.md. Re-read it after every pull.
- Shape (25): `ruff check app` must report nothing. The checker runs Ruff rules E, F, I and B
  (B905: give every `zip()` an explicit `strict=`). Lines at most 100 characters. Functions at
  most 45 lines and at most 8 branches.
- Tests (45): line coverage of `app/`. Keep it at 100%:
  `python -m pytest --cov=app --cov-report=term-missing`.

## Before every push

1. `python -m pytest` passes.
2. Coverage of `app/` is 100%.
3. `ruff check app tests` is clean.
4. `python -m app.demo` prints Dev pays Asha ₹34.00 and Rhea pays Asha ₹33.00.
