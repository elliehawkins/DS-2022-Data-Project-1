# Palmer Penguins ETL Pipeline

A small containerized ETL pipeline. It reads a penguins CSV, cleans it, summarizes
average body mass by species and island, and saves the result to `output/summary.csv`.

## Architecture

![Architecture diagram](assets/architecture.png)

## What it does

| Stage | Responsibility |
|---|---|
| **Extract** | Reads `data/penguins_sample.csv` with pandas (`NA` values become missing). |
| **Transform** | Removes exact duplicate rows, rejects rows missing `species`, `island`, or `body_mass_g`, converts body mass from grams to kilograms, then computes average mass (kg, 2 decimals) and penguin count per species and island. |
| **Load** | Writes the summary to `output/summary.csv`. |

Each run prints metrics: rows read, duplicates removed, rows rejected, rows used, summary rows written, and elapsed seconds.

## Requirements

Docker only. No Python or packages need to be installed on the host.

## Build

```bash
docker build -t penguins-etl .
```

## Run the pipeline

Run from the repository root. The host `output/` folder is mounted into the container, so the result persists after the container exits.

```bash
docker run --rm -v "$(pwd)/output:/app/output" penguins-etl
```

On Windows PowerShell, use `${PWD}` in place of `$(pwd)`. On Linux, if `output/summary.csv` ends up owned by root, add `--user $(id -u):$(id -g)`.

## Run the tests

```bash
docker run --rm penguins-etl pytest -q
```

The command exits with a non-zero status if any test fails.

## Output

Location on the host: `output/summary.csv`

Expected result for the sample data:

```csv
species,island,avg_body_mass_kg,penguin_count
Adelie,Biscoe,3.50,2
Adelie,Torgersen,3.60,3
Gentoo,Biscoe,4.88,3
```

The sample has 10 rows: one is an exact duplicate and one is missing all measurements, so the run reports 1 duplicate removed and 1 row rejected.

## Tests

`tests/test_etl.py` has six tests: extraction, grams-to-kg conversion, duplicate removal and summary values, rejection of a row with missing data, loading, and the complete pipeline compared against `tests/expected_summary.csv`.

## Using the full dataset (optional)

Place the full `penguins.csv` in `data/` and run:

```bash
docker build -t penguins-etl .
docker run --rm -v "$(pwd)/output:/app/output" penguins-etl \
  python src/etl.py --input data/penguins.csv --output output/summary_full.csv
```

## Configuration

No environment variables or credentials are required, so there is no `.env.example`.

## Project layout

```
src/etl.py                 pipeline code
tests/test_etl.py          automated tests
tests/expected_summary.csv expected output for the sample
data/penguins_sample.csv   small fixed sample input
assets/architecture.png    architecture diagram
Dockerfile, requirements.txt, pytest.ini
```

## Credits

- Data: Palmer Penguins dataset. Horst AM, Hill AP, Gorman KB (2020). *palmerpenguins: Palmer Archipelago (Antarctica) penguin data.* https://github.com/allisonhorst/palmerpenguins (CC0). Original data collected by Dr. Kristen Gorman and the Palmer Station LTER.
- `data/penguins_sample.csv` is a small sample adapted from that dataset, with one duplicate row and one missing-value row added or kept on purpose to exercise the cleaning steps.
- Code: written for the Fall 2026 Data Project 1 using Python and pandas.

## License

MIT. See [LICENSE](LICENSE).

## Run without building (extra credit)

A prebuilt image is published to the GitHub Container Registry:

```bash
docker run --rm -v "$(pwd)/output:/app/output" ghcr.io/elliehawkins/penguins-etl:v1.0
```

Run the tests with the same image:

```bash
docker run --rm ghcr.io/elliehawkins/penguins-etl:v1.0 pytest -q
```
