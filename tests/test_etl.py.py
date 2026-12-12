"""Tests for the penguins ETL pipeline, using data/penguins_sample.csv."""

import pandas as pd
from pandas.testing import assert_frame_equal

from etl import clean, extract, load, run_pipeline, summarize

SAMPLE = "data/penguins_sample.csv"
EXPECTED = "tests/expected_summary.csv"


def test_extract_reads_all_rows_and_fields():
    # Sample has 10 data rows and 8 columns.
    df = extract(SAMPLE)
    assert len(df) == 10
    assert list(df.columns) == [
        "species", "island", "bill_length_mm", "bill_depth_mm",
        "flipper_length_mm", "body_mass_g", "sex", "year",
    ]


def test_transform_converts_grams_to_kilograms():
    # 3750 g -> 3.75 kg; first sample row is a 3750 g Adelie.
    cleaned, _ = clean(extract(SAMPLE))
    assert cleaned.iloc[0]["body_mass_kg"] == 3.75


def test_transform_removes_duplicates_and_summarizes():
    # Duplicate Gentoo row counted once: mean of 4500, 5700, 4450 = 4.88 kg.
    cleaned, stats = clean(extract(SAMPLE))
    assert stats["duplicates_removed"] == 1
    gentoo = summarize(cleaned).query("species == 'Gentoo'").iloc[0]
    assert gentoo["avg_body_mass_kg"] == 4.88
    assert gentoo["penguin_count"] == 3


def test_missing_mass_row_is_rejected():
    # The all-NA Adelie/Torgersen row must be rejected, not averaged in.
    cleaned, stats = clean(extract(SAMPLE))
    assert stats["rejected"] == 1
    assert cleaned["body_mass_g"].notna().all()
    assert len(cleaned) == 8


def test_load_saves_expected_fields_and_values(tmp_path):
    summary = pd.DataFrame(
        {"species": ["Adelie"], "island": ["Biscoe"],
         "avg_body_mass_kg": [3.5], "penguin_count": [2]}
    )
    out = load(summary, tmp_path / "nested" / "summary.csv")
    saved = pd.read_csv(out)
    assert list(saved.columns) == [
        "species", "island", "avg_body_mass_kg", "penguin_count"
    ]
    assert saved.iloc[0]["avg_body_mass_kg"] == 3.5


def test_complete_pipeline_matches_expected_output(tmp_path):
    out = tmp_path / "summary.csv"
    run_pipeline(SAMPLE, out)
    assert_frame_equal(pd.read_csv(out), pd.read_csv(EXPECTED))
