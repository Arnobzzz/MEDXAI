"""Grouped SHAP importance."""

from __future__ import annotations

import pandas as pd
import pytest

from medprice_xai.explain import FEATURE_GROUPS, grouped_importance


def _importance_table() -> pd.DataFrame:
    """A synthetic attribution table covering every group, plus one stray feature."""
    return pd.DataFrame(
        {
            "feature": [
                "package_container_no_price",
                "package_size_no_price",
                "dosage_form",
                "strength_num",
                "generic",
                "brand_name",
                "mystery_feature",
            ],
            "mean_abs_shap": [0.40, 0.20, 0.10, 0.05, 0.02, 0.01, 0.99],
        }
    )


def test_grouped_importance_maps_features_to_the_four_groups():
    grouped = grouped_importance(_importance_table())

    assert set(grouped["group"]) == set(FEATURE_GROUPS)
    assert len(grouped) == 4

    totals = dict(zip(grouped["group"], grouped["total_mean_abs_shap"]))
    assert totals["Package and quantity"] == pytest.approx(0.60)
    assert totals["Formulation"] == pytest.approx(0.15)
    assert totals["Generic composition"] == pytest.approx(0.02)
    assert totals["Brand and manufacturer"] == pytest.approx(0.01)


def test_grouped_importance_totals_are_the_sum_over_the_members_present():
    importance = _importance_table()
    lookup = dict(zip(importance["feature"], importance["mean_abs_shap"]))

    grouped = grouped_importance(importance)

    for group, members in FEATURE_GROUPS.items():
        row = grouped[grouped["group"] == group].iloc[0]
        assert row["total_mean_abs_shap"] == pytest.approx(
            sum(lookup.get(member, 0.0) for member in members)
        )
        assert row["members"] == len(members)


def test_a_feature_outside_every_group_contributes_nothing():
    grouped = grouped_importance(_importance_table())

    total = grouped["total_mean_abs_shap"].sum()

    assert total == pytest.approx(0.60 + 0.15 + 0.02 + 0.01)
    # the stray feature is the biggest attribution in the table and is still
    # counted nowhere
    assert total < 0.99


def test_grouped_importance_is_sorted_by_total():
    grouped = grouped_importance(_importance_table())

    totals = grouped["total_mean_abs_shap"].tolist()

    assert totals == sorted(totals, reverse=True)


def test_grouped_importance_with_an_empty_table_is_all_zero():
    empty = pd.DataFrame({"feature": [], "mean_abs_shap": []})

    grouped = grouped_importance(empty)

    assert len(grouped) == 4
    assert (grouped["total_mean_abs_shap"] == 0.0).all()
