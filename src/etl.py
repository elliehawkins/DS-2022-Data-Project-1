"""Palmer Penguins ETL pipeline.

Extract a penguins CSV, clean it (drop duplicates, reject rows missing key
fields, convert body mass from grams to kilograms), summarize average mass by
species and island, and load the result to a CSV file.
"""

import argparse
import time
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ["species", "island", "body_mass_g"]


def extract(path):
    """Read the penguins CSV into a DataFrame ("NA" values become NaN)."""
    return pd.read_csv(path)


def clean(df):
    """Remove duplicates, reject rows missing required fields, add body_mass_kg.

    Returns the cleaned DataFrame and a dict of counts for run metrics.
    """
    rows_read = len(df)
    deduped = df.drop_duplicates()
    valid = deduped.dropna(subset=REQUIRED_COLUMNS)
    valid = valid.assign(body_mass_kg=valid["body_mass_g"] / 1000)
    stats = {
        "read": rows_read,
        "duplicates_removed": rows_read - len(deduped),
        "rejected": len(deduped) - len(valid),
        "written_rows_used": len(valid),
    }
    return valid, stats


def summarize(df):
    """Average body mass (kg) and penguin count per species and island."""
    summary = df.groupby(["species", "island"], as_index=False).agg(
        avg_body_mass_kg=("body_mass_kg", "mean"),
        penguin_count=("body_mass_kg", "size"),
    )
    summary["avg_body_mass_kg"] = summary["avg_body_mass_kg"].round(2)
    return summary


def transform(df):
    """Run cleaning and summarizing. Returns (summary, stats)."""
    cleaned, stats = clean(df)
    return summarize(cleaned), stats


def load(df, out_path):
    """Save the summary to out_path, creating the folder if needed."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False, float_format="%.2f")
    return out_path


def run_pipeline(input_path, output_path):
    """Run extract -> transform -> load and return (summary, stats)."""
    start = time.perf_counter()
    summary, stats = transform(extract(input_path))
    load(summary, output_path)
    stats["summary_rows_written"] = len(summary)
    stats["elapsed_seconds"] = round(time.perf_counter() - start, 3)
    return summary, stats


def main():
    parser = argparse.ArgumentParser(description="Palmer Penguins ETL")
    parser.add_argument("--input", default="data/penguins_sample.csv")
    parser.add_argument("--output", default="output/summary.csv")
    args = parser.parse_args()

    _, stats = run_pipeline(args.input, args.output)
    print(f"Saved summary to {args.output}")
    for key, value in stats.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
