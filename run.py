import argparse
import yaml
import pandas as pd
import numpy as np
import json
import logging
import time
import sys
import os
import io

def setup_logging(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    console = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.INFO)
    logging.getLogger('').addHandler(console)

def write_metrics(output_path, metrics_data):
    with open(output_path, 'w') as f:
        json.dump(metrics_data, f, indent=4)
    print(json.dumps(metrics_data, indent=4))

def main():
    start_time = time.perf_counter()
    
    parser = argparse.ArgumentParser(description="MLOps Batch Job")
    parser.add_argument("--input", required=True, help="Input CSV file path")
    parser.add_argument("--config", required=True, help="Config YAML file path")
    parser.add_argument("--output", required=True, help="Output metrics JSON path")
    parser.add_argument("--log-file", dest="log_file", required=True, help="Log file path")
    args = parser.parse_args()

    setup_logging(args.log_file)
    logging.info("Job started.")
    
    version = "unknown"

    try:
        if not os.path.exists(args.config):
            raise FileNotFoundError(f"Config file missing: {args.config}")
            
        with open(args.config, 'r') as f:
            config = yaml.safe_load(f)
            
        required_keys = ['seed', 'window', 'version']
        if not config or not all(key in config for key in required_keys):
            raise ValueError(f"Invalid config structure. Must contain {required_keys}")
            
        version = config['version']
        seed = config['seed']
        window = config['window']
        
        np.random.seed(seed)
        logging.info(f"Config loaded + validated: seed={seed}, window={window}, version={version}")

        # Load + Validate Dataset
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Input file missing: {args.input}")
            
        try:
            df = pd.read_csv(args.input)
            with open(args.input, 'r', encoding='utf-8', errors='ignore') as f:
                raw_text = f.read()
            
            clean_text = raw_text.replace('"', '')
            
            df = pd.read_csv(io.StringIO(clean_text))
            
            df.columns = df.columns.str.strip().str.lower()
        except pd.errors.EmptyDataError:
            raise ValueError("Empty file: Input CSV has no columns or data")
        except Exception as e:
            raise ValueError(f"Invalid CSV format: {e}")

        if df.empty:
            raise ValueError("Dataset is empty (no rows)")
            
        if 'close' not in df.columns:
            raise ValueError("Missing required column: 'close'")
            
        logging.info(f"Dataset loaded successfully. Rows loaded: {len(df)}")

        # Rolling Mean 
        logging.info("Computing rolling mean on 'close'...")
        rolling_mean = df['close'].rolling(window=window).mean()

        logging.info("Generating signals...")
        # signal = 1 if close > rolling_mean, else 0. 
        # (close > NaN evaluates to False, automatically handling the first window-1 rows with a 0 signal).
        signal = (df['close'] > rolling_mean).astype(int)

        # Metrics + Timing
        rows_processed = len(df)
        signal_rate = float(signal.mean())
        latency_ms = int((time.perf_counter() - start_time) * 1000)

        metrics = {
            "version": version,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": round(signal_rate, 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }

        logging.info("Processing complete. Metrics summary calculated.")
        write_metrics(args.output, metrics)
        logging.info("Job ended successfully. Status: success")
        sys.exit(0)

    except Exception as e:
        logging.error(f"Validation error / Exception: {str(e)}")
        error_metrics = {
            "version": version,
            "status": "error",
            "error_message": str(e)
        }
        write_metrics(args.output, error_metrics)
        logging.info("Job ended with errors. Status: error")
        sys.exit(1)

if __name__ == "__main__":
    main()