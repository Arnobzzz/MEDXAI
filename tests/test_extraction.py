"""Price extraction from free-text package descriptions.

The rule under test is the one the paper's dataset statistics depend on:
take the FIRST Taka amount in the description.
"""

from __future__ import annotations

import math

import pandas as pd
import pytest

from medprice_xai.extraction import (
    PRICE_PATTERN,
    build_clean_table,
    extract_taka_amount,
    extract_target_price,
    strip_prices,
)

TAKA = "\u09f3"


def test_extract_taka_amount_returns_the_first_amount():
    assert extract_taka_amount(f"100 ml bottle: {TAKA} 397.00,") == pytest.approx(397.0)


def test_extract_taka_amount_handles_thousands_separators():
    assert extract_taka_amount(f"{TAKA} 1,250.00") == pytest.approx(1250.0)
    assert extract_taka_amount(
        f"Unit Price: {TAKA} 18.00,(30's pack: {TAKA} 540.00),"
    ) == pytest.approx(18.0)


def test_extract_taka_amount_returns_nan_when_the_string_has_no_taka_amount():
    assert math.isnan(extract_taka_amount("100 ml bottle: 397.00"))
    assert math.isnan(extract_taka_amount("no price here"))
    assert math.isnan(extract_taka_amount(""))
    assert math.isnan(extract_taka_amount(None))
    assert math.isnan(extract_taka_amount(float("nan")))


def test_documented_rule_takes_the_first_of_two_amounts():
    """The published dataset statistics come from taking the first amount."""
    text = f"{TAKA} 18.00,(30's pack: {TAKA} 540.00),"

    assert extract_taka_amount(text) == pytest.approx(18.0)


def test_the_last_amount_would_give_a_different_value():
    """Pins the rule: the trailing pack price is not the price of the pack.

    Taking the last amount instead would move the median of the dataset from
    16.04 BDT to 220 BDT, so the choice of rule is not cosmetic.
    """
    text = f"Unit Price: {TAKA} 18.00,(30's pack: {TAKA} 540.00),"

    amounts = [float(match.replace(",", "")) for match in PRICE_PATTERN.findall(text)]
    first = extract_taka_amount(text)
    last = amounts[-1]

    assert amounts == pytest.approx([18.0, 540.0])
    assert first == pytest.approx(amounts[0])
    assert first == pytest.approx(18.0)
    assert last == pytest.approx(540.0)
    assert first != pytest.approx(last)


def test_strip_prices_removes_every_amount_and_keeps_the_rest():
    text = f"500 mg vial: {TAKA} 28.43,(5's pack: {TAKA} 142.15),"

    stripped = strip_prices(text)

    assert TAKA not in stripped
    assert "500 mg vial" in stripped
    assert "(5's pack" in stripped
    assert "28.43" not in stripped
    assert "142.15" not in stripped


def test_strip_prices_on_text_without_a_price_leaves_it_alone():
    assert strip_prices("100 ml bottle") == "100 ml bottle"
    assert strip_prices(None) == ""
    assert strip_prices(float("nan")) == ""


def test_extract_target_price_maps_the_column_to_numbers():
    frame = pd.DataFrame(
        {"package_container": [f"100 ml bottle: {TAKA} 397.00,", "no price"]}
    )

    prices = extract_target_price(frame)

    assert prices.iloc[0] == pytest.approx(397.0)
    assert math.isnan(prices.iloc[1])


def test_extract_target_price_raises_key_error_when_the_column_is_missing():
    frame = pd.DataFrame({"brand_id": [1, 2]})

    with pytest.raises(KeyError):
        extract_target_price(frame)


def test_build_clean_table_drops_rows_with_no_parsable_price(medicine_table):
    frame, report = build_clean_table(medicine_table)

    assert report["rows_without_price"] == 3
    assert frame["target_price"].notna().all()
    # the three dropped rows are the empty cell and the two rows whose amount
    # carries no Taka sign
    assert len(frame) == (
        medicine_table.shape[0] - report["rows_without_price"] - report["rows_non_positive"]
    )


def test_build_clean_table_drops_rows_with_a_non_positive_price(medicine_table):
    frame, report = build_clean_table(medicine_table)

    assert report["rows_non_positive"] == 1
    assert (frame["target_price"] > 0).all()
    assert 0.0 not in frame["target_price"].tolist()


def test_build_clean_table_report_accounting_adds_up(medicine_table):
    _frame, report = build_clean_table(medicine_table)

    assert (
        report["raw_rows"]
        - report["rows_without_price"]
        - report["rows_non_positive"]
        == report["valid_rows"]
    )
    assert report["raw_rows"] == len(medicine_table)
    assert report["valid_rows"] == 8
    assert report["price_source_column"] == "package_container"


def test_build_clean_table_report_price_statistics_match_the_kept_rows(clean_table):
    _frame, report = build_clean_table(clean_table)

    assert report["price_min_bdt"] == pytest.approx(clean_table["target_price"].min())
    assert report["price_max_bdt"] == pytest.approx(clean_table["target_price"].max())
    assert report["price_median_bdt"] == pytest.approx(clean_table["target_price"].median())


def test_build_clean_table_keeps_the_first_amount_of_a_multi_amount_row(medicine_table):
    frame, _report = build_clean_table(medicine_table)

    prices = frame["target_price"].tolist()
    assert pytest.approx(18.0) in prices
    assert pytest.approx(28.43) in prices
    # the pack prices that follow must not leak in as the row's own price
    assert pytest.approx(540.0) not in prices
    assert pytest.approx(142.15) not in prices
