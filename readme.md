# MetaStackerBandit - MLOps Batch Job

A minimal MLOps-style batch job that computes a rolling mean and generates trading signals based on OHLCV data.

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
    "value": 0.4990,
    "latency_ms": 127,
    "seed": 42,
    "status": "success"
}