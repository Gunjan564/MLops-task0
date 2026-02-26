# MetaStackerBandit - MLOps Batch Job

A production-ready MLOps batch job that computes a rolling mean and generates trading signals based on OHLCV data. 

## Approach & Reasoning
To ensure a true "production mindset", this pipeline was built with resilience and observability in mind:
* **Programmatic Data Cleaning:** Real-world data is rarely perfect. The provided `data.csv` contained full rows wrapped in hidden double-quotes (a common Excel export artifact). Instead of manually editing the CSV, the pipeline programmatically reads the raw text, strips the quotes, and passes clean data to Pandas via `io.StringIO`. This ensures upstream data anomalies don't break the automated pipeline.
* **Vectorized Processing:** Signal generation relies entirely on vectorized Pandas operations for maximum speed and efficiency. 
* **Strict Observability:** Python's native logging is routed strictly to `run.log`. The standard output (`stdout`) is reserved entirely for the final `metrics.json` dump, ensuring automated downstream systems can parse the JSON without log text corrupting it.
* **Graceful Failure:** If a critical error occurs (e.g., missing columns), the script catches the exception, logs the stack trace, and outputs an error-formatted JSON rather than a hard crash.

## Local Run Instructions
1. Ensure Python 3.9+ is installed.
2. Install dependencies:
   `pip install -r requirements.txt`
3. Execute the pipeline:
   `python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log`

## Docker Run Instructions
To build and run the containerized pipeline, execute exactly:
1. `docker build -t mlops-task .`
2. `docker run --rm mlops-task`

## Example `metrics.json` Output
```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4989,
    "latency_ms": 81,
    "seed": 42,
    "status": "success"
}