FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY pytest.ini .
COPY src/ src/
COPY tests/ tests/
COPY data/ data/

# Default: run the pipeline on the sample data.
# The host's ./output folder is mounted at /app/output at run time.
CMD ["python", "src/etl.py", "--input", "data/penguins_sample.csv", "--output", "output/summary.csv"]
