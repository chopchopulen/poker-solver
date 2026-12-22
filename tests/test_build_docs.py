import pytest

from scripts.build_docs import lookup, render

DATA = {"r": {"a": {"1.0": {"mean": 2.345, "se": 0.12, "n": 5}}, "rows": [{"stack": 5, "x": 1}, {"stack": 10, "x": 0.25}]}}


def test_lookup_by_key_index_and_match():
    assert lookup(DATA, "r/a/1.0/mean") == 2.345
    assert lookup(DATA, "r/rows/1/x") == 0.25
    assert lookup(DATA, "r/rows/stack=10/x") == 0.25


def test_formats():
    assert render("{{r/rows/stack=10/x|.1f}}", DATA) == "0.2"
    assert render("{{r/rows/stack=10/x|x100 .0f}}%", DATA) == "25%"
    assert render("{{r/rows/stack=10/x|x-1 +.2f}}", DATA) == "-0.25"
    assert render("{{r/a/1.0|pm .2f}}", DATA) == "2.35 ± 0.12" or render("{{r/a/1.0|pm .2f}}", DATA) == "2.34 ± 0.12"


def test_missing_number_fails_loudly():
    with pytest.raises(KeyError):
        render("{{r/nope|.1f}}", DATA)
