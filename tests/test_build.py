"""Tests for the canonical table build."""

import pandas as pd

from medxai import build, clean_text, derive_product_id, match_columns, to_bool, to_number


def test_to_number_parses_messy_source_text():
    assert to_number("BDT 12.50") == 12.5
    assert to_number("1,200") == 1200.0
    assert to_number("12 Tk") == 12.0
    assert to_number("") is None
    assert to_number("free") is None


def test_to_bool_maps_usual_spellings_and_leaves_ambiguity_unknown():
    assert to_bool("Yes") is True
    assert to_bool("NO") is False
    assert to_bool("1") is True
    assert to_bool("maybe") is None
    assert to_bool(None) is None


def test_clean_text_never_invents_a_value():
    assert clean_text("  Napa  ") == "Napa"
    assert clean_text("") is None
    assert clean_text("   ") is None
    assert clean_text(None) is None


def test_derive_product_id_is_stable_across_calls():
    row = {"brand_name": "Napa", "generic_name": "Paracetamol", "strength": 500.0,
           "dosage_form": "Tablet", "pack_size": 10.0, "manufacturer": "Square"}
    assert derive_product_id(row) == derive_product_id(dict(row))
    assert derive_product_id(row).startswith("p_")


def test_derive_product_id_distinguishes_different_packs():
    base = {"brand_name": "Napa", "generic_name": "Paracetamol", "strength": 500.0,
            "dosage_form": "Tablet", "pack_size": 10.0, "manufacturer": "Square"}
    other = dict(base, pack_size=20.0)
    assert derive_product_id(base) != derive_product_id(other)


def test_build_derives_product_id_and_price_per_mg():
    df = pd.DataFrame({
        "brand_name": ["Napa"],
        "mrrp_bdt": [25.0],
        "strength": [500.0],
        "strength_unit": ["mg"],
        "pack_size": [10.0],
    })
    mapping = match_columns(df.columns)
    out = build(df, mapping, source_id="test")
    assert out.loc[0, "product_id"].startswith("p_")
    assert out.loc[0, "price_per_mg"] == 0.005
    assert out.loc[0, "source_id"] == "test"


def test_build_leaves_price_per_mg_empty_for_non_mg_units():
    df = pd.DataFrame({
        "brand_name": ["Syrup"],
        "mrrp_bdt": [55.0],
        "strength": [120.0],
        "strength_unit": ["ml"],
        "pack_size": [100.0],
    })
    mapping = match_columns(df.columns)
    out = build(df, mapping)
    assert pd.isna(out.loc[0, "price_per_mg"])


def test_build_ignores_a_product_id_supplied_by_the_source():
    df = pd.DataFrame({
        "brand_name": ["Napa"],
        "mrrp_bdt": [25.0],
        "product_id": ["source-supplied-id"],
    })
    mapping = match_columns(df.columns)
    out = build(df, mapping)
    assert out.loc[0, "product_id"] != "source-supplied-id"
