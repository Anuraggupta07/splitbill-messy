# SplitBill rules for Claude Code

SPEC.md is the contract and the only source of truth. Never edit SPEC.md. When the code and
SPEC.md disagree, the code is wrong. Re-read SPEC.md after every pull.

## Contract rules (from SPEC.md, one per line)

- Amounts are rupee strings with exactly 2 decimal places, such as `"100.00"`.
- Split each expense equally in whole rupees (₹1 units), in the order the participants are listed.
- Each leftover ₹1 goes to the next earlier name in the expense.
- The payer is owed 100% of the amount, then owes their own share like everyone else.
- Asha pays `"100.00"` for Dev, Rhea, Asha: Dev pays Asha `34.00`, Rhea pays Asha `33.00`.
- `POST /groups` with `name` and `participants` returns `201` and `{id, name, participants}`.
- `POST /groups/{id}/expenses` with `payer`, `amount`, `description`, optional `participants` returns `201`.
- `GET /groups/{id}/settlement` returns `{transfers: [{from, to, amount}]}`.
- A missing group returns `404`.
- A bad amount returns `400` or `422`, never `500`.
- A payer or participant who is not in the group returns `400` or `422`, never `500`.
- A blank group name or a blank participant returns `400` or `422`, never `500`.
- Omitted participants means the whole group, in the group's order.
- Paying only for yourself creates 0 transfers.
- Names are stored exactly as given, apostrophes included: `O'Brien` is valid.

## Scoring rules (from the workshop deck and checker)

- Score is out of 100: tests 45, contract 30, shape 25.
- Tests: line coverage of `app/` must stay at 100%. At or below 40% scores 0.
- Shape: lines in `app/` at most 100 characters.
- Shape: Ruff rules E, F, I and B report 0 findings in `app/`. Every `zip()` needs `strict=`.
- Shape: functions at most 45 lines and at most 8 branches.

## Code rules

- Every SPEC.md check lives in `app/rules.py`. ValueError means `422`, NotFound means `404`.
- `app/exceptions.py` maps NotFound to `404`, ValueError to `422`, anything else to `500`.
- Money is whole paise (₹1 = 100 paise) in `app/currency_utils.py`. Never use floats for money.
- `app/settlement_engine.py` pairs debtors and creditors in group order.
- `app/db.py` uses `?` parameters only. Never build SQL by pasting text.
- Routes in `app/routes_*.py` stay thin: load, call a rule, store, respond.
- Do not change URLs, public names, SPEC.md or existing tests.

## Before every push

1. `python -m pytest --cov=app --cov-report=term-missing` passes with 100% coverage.
2. `ruff check app tests` reports nothing.
3. `python -m app.demo` prints `Dev pays Asha ₹34.00` and `Rhea pays Asha ₹33.00`.
