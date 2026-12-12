import runpy
import sys

import pytest

from app import demo
from app.currency_utils import format_paise, parse_paise, split_paise


@pytest.mark.parametrize(
    "value, paise",
    [("100.00", 10000), (" 12.5 ", 1250), ("0.01", 1), (100, 10000), (2.25, 225)],
)
def test_parse_paise_accepts_rupee_amounts(value, paise):
    assert parse_paise(value) == paise


@pytest.mark.parametrize(
    "value",
    ["abc", "-1", "0", "0.001", "NaN", "Infinity", "sNaN", "1e999999999", "1000000000000.01"]
    + [None, False],
)
def test_parse_paise_refuses_bad_amounts(value):
    with pytest.raises(ValueError):
        parse_paise(value)


@pytest.mark.parametrize("paise, text", [(3400, "34.00"), (5, "0.05"), (123456, "1234.56")])
def test_format_paise(paise, text):
    assert format_paise(paise) == text


@pytest.mark.parametrize(
    "total, count, shares",
    [
        (10000, 3, [3400, 3300, 3300]),
        (20000, 3, [6700, 6700, 6600]),
        (9900, 3, [3300, 3300, 3300]),
        (10050, 3, [3400, 3350, 3300]),
        (999, 1, [999]),
    ],
)
def test_split_paise(total, count, shares):
    assert split_paise(total, count) == shares
    assert sum(shares) == total


def test_demo_prints_the_correct_dinner(capsys, tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", str(tmp_path / "demo.db"))
    demo.main()
    lines = capsys.readouterr().out.splitlines()
    assert lines[1:] == ["Dev pays Asha ₹34.00", "Rhea pays Asha ₹33.00"]


def test_demo_runs_as_a_module(capsys, tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", str(tmp_path / "demo.db"))
    monkeypatch.delitem(sys.modules, "app.demo", raising=False)
    runpy.run_module("app.demo", run_name="__main__")
    assert "Dev pays Asha ₹34.00" in capsys.readouterr().out
