"""
FinBERT Remote Prediction Client.

A robust client script to fetch predictions from the deployed FinBERT API endpoint
with comprehensive error handling, retry policies, latency instrumentation, and
batch processing support for CSV and Excel (.xlsx, .xls) files.

Usage:
    # Single text prediction
    python scripts/predict_client.py --text "Payment of USD 5,000 for INVOICE-2024-9988 to ACME Corp"

    # Process CSV or Excel file
    python scripts/predict_client.py --input-file data/input.xlsx --text-col "Free_Text" --output-file data/output.xlsx
    python scripts/predict_client.py --input-file data/transactions.csv --concurrency 5

    # Interactive mode
    python scripts/predict_client.py

    # Benchmark latency test
    python scripts/predict_client.py --benchmark --count 10
"""

import argparse
import json
import logging
import os
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
from zoneinfo import ZoneInfo

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("FinBERTClient")

DEFAULT_URL = "http://localhost:8000/predict"


class FinBERTPredictionError(Exception):
    """Custom exception raised for prediction API failures."""

    def __init__(self, message: str, status_code: Optional[int] = None, response_text: Optional[str] = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_text = response_text


class FinBERTRemoteClient:
    """Client for querying the deployed FinBERT FastAPI inference service."""

    def __init__(
        self,
        endpoint_url: str = DEFAULT_URL,
        timeout: Tuple[float, float] = (3.05, 15.0),
        max_retries: int = 3,
        backoff_factor: float = 0.5,
    ):
        """
        Initialize the FinBERT remote client.

        Args:
            endpoint_url: The full URL to the /predict endpoint.
            timeout: Tuple of (connect_timeout, read_timeout) in seconds.
            max_retries: Number of retries on idempotent network/server failures.
            backoff_factor: Exponential backoff factor between retries.
        """
        self.endpoint_url = endpoint_url.rstrip("/")
        self.timeout = timeout

        # Initialize persistent session with connection pooling & retry strategy
        self.session = requests.Session()
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["POST", "GET"],
            raise_on_status=False,
        )
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=20,
            pool_maxsize=50,
        )
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def check_health(self) -> Dict[str, Any]:
        """Check if the remote service is healthy."""
        health_url = self.endpoint_url.rsplit("/", 1)[0] + "/health"
        start_time = time.perf_counter()
        try:
            resp = self.session.get(health_url, timeout=(2.0, 5.0))
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            resp.raise_for_status()
            return {
                "status": "healthy",
                "status_code": resp.status_code,
                "latency_ms": round(elapsed_ms, 2),
                "data": resp.json()
                if resp.headers.get("content-type", "").startswith("application/json")
                else resp.text,
            }
        except Exception as e:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            return {
                "status": "unhealthy",
                "error": str(e),
                "latency_ms": round(elapsed_ms, 2),
            }

    def predict(self, text: str) -> Dict[str, Any]:
        """
        Send text for NER prediction and track end-to-end client latency and server latency.

        Args:
            text: Input string to extract entities from.

        Returns:
            Dict containing:
                - success: bool
                - text: input text
                - cleaned_text: preprocessed text from server
                - entities: list of recognized entities
                - client_latency_ms: client-side round-trip time in milliseconds
                - server_latency_ms: server-side inference time in milliseconds (if reported)
                - network_overhead_ms: client_latency_ms - server_latency_ms
                - status_code: HTTP response status code
                - error: Error message if failed, else None
        """
        if not isinstance(text, str):
            text = str(text) if text is not None else ""

        payload = {"text": text}
        start_time = time.perf_counter()

        try:
            response = self.session.post(
                self.endpoint_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=self.timeout,
            )
            client_latency_ms = (time.perf_counter() - start_time) * 1000

            # Check HTTP Status
            if response.status_code != 200:
                error_msg = f"HTTP {response.status_code}: {response.text}"
                logger.error(f"API request failed: {error_msg}")
                return {
                    "success": False,
                    "text": text,
                    "cleaned_text": None,
                    "entities": [],
                    "client_latency_ms": round(client_latency_ms, 2),
                    "server_latency_ms": None,
                    "network_overhead_ms": None,
                    "status_code": response.status_code,
                    "error": error_msg,
                }

            # Parse JSON body
            try:
                data = response.json()
            except json.JSONDecodeError as json_err:
                error_msg = f"Failed to parse JSON response: {str(json_err)}"
                logger.error(error_msg)
                return {
                    "success": False,
                    "text": text,
                    "cleaned_text": None,
                    "entities": [],
                    "client_latency_ms": round(client_latency_ms, 2),
                    "server_latency_ms": None,
                    "network_overhead_ms": None,
                    "status_code": response.status_code,
                    "error": error_msg,
                }

            server_latency_ms = None
            server_breakdown_ms = None
            if "latency" in data and isinstance(data["latency"], dict):
                server_latency_ms = data["latency"].get("total_ms")
                server_breakdown_ms = data["latency"].get("breakdown_ms")

            network_overhead_ms = (
                round(client_latency_ms - server_latency_ms, 2) if server_latency_ms is not None else None
            )

            return {
                "success": True,
                "text": data.get("text", text),
                "cleaned_text": data.get("cleaned_text", text),
                "entities": data.get("entities", []),
                "client_latency_ms": round(client_latency_ms, 2),
                "server_latency_ms": server_latency_ms,
                "server_breakdown_ms": server_breakdown_ms,
                "network_overhead_ms": network_overhead_ms,
                "status_code": response.status_code,
                "error": None,
            }

        except requests.exceptions.Timeout as e:
            client_latency_ms = (time.perf_counter() - start_time) * 1000
            error_msg = f"Request timed out after {self.timeout}s: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "text": text,
                "cleaned_text": None,
                "entities": [],
                "client_latency_ms": round(client_latency_ms, 2),
                "server_latency_ms": None,
                "network_overhead_ms": None,
                "status_code": None,
                "error": error_msg,
            }

        except requests.exceptions.ConnectionError as e:
            client_latency_ms = (time.perf_counter() - start_time) * 1000
            error_msg = f"Connection failed to {self.endpoint_url}: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "text": text,
                "cleaned_text": None,
                "entities": [],
                "client_latency_ms": round(client_latency_ms, 2),
                "server_latency_ms": None,
                "network_overhead_ms": None,
                "status_code": None,
                "error": error_msg,
            }

        except requests.exceptions.RequestException as e:
            client_latency_ms = (time.perf_counter() - start_time) * 1000
            error_msg = f"Request failed: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "text": text,
                "cleaned_text": None,
                "entities": [],
                "client_latency_ms": round(client_latency_ms, 2),
                "server_latency_ms": None,
                "network_overhead_ms": None,
                "status_code": None,
                "error": error_msg,
            }

    def predict_batch_concurrent(
        self, texts: List[str], max_workers: int = 5
    ) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Send multiple prediction requests concurrently and calculate aggregated statistics.

        Args:
            texts: List of texts to predict.
            max_workers: Number of concurrent threads.

        Returns:
            Tuple of (results_list, summary_statistics_dict)
        """
        results: List[Dict[str, Any]] = [None] * len(texts)  # preserve order
        total_start = time.perf_counter()

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_idx = {executor.submit(self.predict, text): idx for idx, text in enumerate(texts)}
            for future in as_completed(future_to_idx):
                idx = future_to_idx[future]
                try:
                    results[idx] = future.result()
                except Exception as e:
                    results[idx] = {
                        "success": False,
                        "text": texts[idx],
                        "error": str(e),
                        "client_latency_ms": None,
                    }

        total_wall_time_s = time.perf_counter() - total_start

        # Compute summary statistics
        successes = [r for r in results if r and r.get("success")]
        failures = [r for r in results if not r or not r.get("success")]
        client_latencies = [r["client_latency_ms"] for r in successes if r.get("client_latency_ms") is not None]
        server_latencies = [r["server_latency_ms"] for r in successes if r.get("server_latency_ms") is not None]

        summary = {
            "total_requests": len(texts),
            "successful_requests": len(successes),
            "failed_requests": len(failures),
            "success_rate_pct": round((len(successes) / len(texts)) * 100, 2) if texts else 0.0,
            "total_wall_time_s": round(total_wall_time_s, 3),
            "throughput_rps": round(len(texts) / total_wall_time_s, 2) if total_wall_time_s > 0 else 0.0,
            "client_latency_ms": {
                "avg": round(statistics.mean(client_latencies), 2) if client_latencies else 0.0,
                "min": round(min(client_latencies), 2) if client_latencies else 0.0,
                "max": round(max(client_latencies), 2) if client_latencies else 0.0,
                "p50": round(statistics.median(client_latencies), 2) if client_latencies else 0.0,
            },
            "server_latency_ms": {
                "avg": round(statistics.mean(server_latencies), 2) if server_latencies else 0.0,
                "min": round(min(server_latencies), 2) if server_latencies else 0.0,
                "max": round(max(server_latencies), 2) if server_latencies else 0.0,
            }
            if server_latencies
            else None,
        }

        return results, summary

    def process_file(
        self,
        input_path: str,
        text_col: Optional[str] = None,
        output_path: Optional[str] = None,
        concurrency: int = 5,
        progress_step: int = 25,
    ) -> str:
        """
        Read CSV or Excel file, fetch predictions concurrently from deployed FinBERT endpoint,
        and save the enriched file.

        Args:
            input_path: Path to input CSV or Excel (.xlsx, .xls) file.
            text_col: Name of column containing input text (auto-detected if None).
            output_path: Destination path for output file (auto-generated if None).
            concurrency: Number of parallel worker threads.
            progress_step: Frequency of logging row processing progress.

        Returns:
            Path to saved output file.
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")

        print(f"\n📂 Reading input file: {input_path}")
        is_csv = input_path.lower().endswith(".csv")

        # Load DataFrame
        if is_csv:
            try:
                df = pd.read_csv(input_path, encoding="utf-8")
            except UnicodeDecodeError:
                df = pd.read_csv(input_path, encoding="latin1")
        elif input_path.lower().endswith((".xlsx", ".xls")):
            df = pd.read_excel(input_path)
        else:
            raise ValueError(f"Unsupported file format for {input_path}. Please supply .csv, .xlsx, or .xls file.")

        print(f" Loaded {len(df)} rows across {len(df.columns)} columns.")

        # Resolve Text Column
        if not text_col:
            candidate_cols = [
                "text",
                "Text",
                "Free_Text",
                "free_text",
                "narration",
                "Narration",
                "description",
                "message",
            ]
            for col in candidate_cols:
                if col in df.columns:
                    text_col = col
                    break
            if not text_col:
                # Fallback to the first object/string column
                for col in df.columns:
                    if df[col].dtype == "object":
                        text_col = col
                        break
            if not text_col:
                text_col = df.columns[0]
            print(f"ℹ️ Auto-selected text column: '{text_col}'")
        else:
            if text_col not in df.columns:
                raise KeyError(f"Column '{text_col}' not found in dataframe. Available columns: {list(df.columns)}")

        # Auto-generate output path if not specified
        if not output_path:
            timestamp = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y%m%d_%H%M%S")
            base, ext = os.path.splitext(input_path)
            output_path = f"{base}_predictions_{timestamp}{ext}"

        texts = [str(t) if pd.notna(t) else "" for t in df[text_col]]
        total_rows = len(texts)

        print(f"🚀 Running inference on {total_rows} rows (Concurrency: {concurrency})...")
        start_time = time.perf_counter()

        formatted_predictions = []
        entities_json_list = []
        latencies_list = []
        statuses_list = []

        # Predict concurrently with progress tracking
        results, summary = self.predict_batch_concurrent(texts, max_workers=concurrency)

        for res in results:
            if res.get("success"):
                entities = res.get("entities", [])
                ent_str = ", ".join(f"{e.get('entity')} - {e.get('value')}" for e in entities)
                formatted_predictions.append(ent_str)
                entities_json_list.append(json.dumps(entities, ensure_ascii=False))
                latencies_list.append(res.get("client_latency_ms"))
                statuses_list.append("SUCCESS")
            else:
                formatted_predictions.append("")
                entities_json_list.append("[]")
                latencies_list.append(res.get("client_latency_ms"))
                statuses_list.append(f"FAILED: {res.get('error')}")

        # Add enriched columns
        df["Predictions"] = formatted_predictions
        df["Entities_JSON"] = entities_json_list
        df["Latency_ms"] = latencies_list
        df["Status"] = statuses_list

        # Save output
        print(f"💾 Saving enriched predictions to: {output_path}")
        if output_path.lower().endswith(".csv"):
            df.to_csv(output_path, index=False, encoding="utf-8")
        else:
            df.to_excel(output_path, index=False)

        print("\n" + "=" * 60)
        print(" Processing Completed Successfully!")
        print(f" Output File    : {output_path}")
        print(f" Total Rows     : {summary['total_requests']}")
        print(f" Successful     : {summary['successful_requests']}")
        print(f" Failed         : {summary['failed_requests']}")
        print(f" Wall Time      : {summary['total_wall_time_s']} s")
        print(f" Throughput     : {summary['throughput_rps']} rows/sec")
        print(
            f" Avg Latency    : {summary['client_latency_ms']['avg']} ms (p50: {summary['client_latency_ms']['p50']} ms)"
        )
        print("=" * 60 + "\n")

        return output_path


def format_prediction_result(res: Dict[str, Any]) -> str:
    """Format single prediction result nicely for terminal output."""
    lines = []
    lines.append("=" * 60)
    lines.append(f"Input Text: {res.get('text')}")
    if res.get("cleaned_text") and res.get("cleaned_text") != res.get("text"):
        lines.append(f"Cleaned   : {res.get('cleaned_text')}")

    if res.get("success"):
        entities = res.get("entities", [])
        lines.append(f"Entities Found: {len(entities)}")
        for idx, ent in enumerate(entities, 1):
            lbl = ent.get("entity", "UNKNOWN")
            val = ent.get("value", "")
            conf = ent.get("confidence", 0.0)
            lines.append(f"  [{idx}] {lbl:<22} -> '{val}' (conf: {conf:.4f})")

        c_lat = res.get("client_latency_ms")
        s_lat = res.get("server_latency_ms")
        s_breakdown = res.get("server_breakdown_ms")
        net_overhead = res.get("network_overhead_ms")
        latency_str = f"Latency   : Total E2E = {c_lat} ms"
        if s_lat is not None:
            latency_str += f" | Server = {s_lat} ms | Network Overhead = {net_overhead} ms"
        lines.append(latency_str)
        if s_breakdown and isinstance(s_breakdown, dict):
            breakdown_parts = [f"{k}: {v}ms" for k, v in s_breakdown.items() if k != "total_pipeline_ms"]
            lines.append(f"  Breakdown : {', '.join(breakdown_parts)}")
    else:
        lines.append(f"Status    : FAILED (HTTP {res.get('status_code')})")
        lines.append(f"Error     : {res.get('error')}")
        if res.get("client_latency_ms") is not None:
            lines.append(f"Latency   : {res.get('client_latency_ms')} ms")
    lines.append("=" * 60)
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="FinBERT Remote Prediction Client")
    parser.add_argument("--url", default=DEFAULT_URL, help="Endpoint URL (default: %(default)s)")
    parser.add_argument("--text", type=str, help="Single text to classify")
    parser.add_argument("--input-file", "-i", type=str, help="Path to input Excel (.xlsx, .xls) or CSV (.csv) file")
    parser.add_argument(
        "--text-col", "-c", type=str, help="Column name containing text to predict (auto-detected if omitted)"
    )
    parser.add_argument("--output-file", "-o", type=str, help="Path to output file (auto-generated if omitted)")
    parser.add_argument("--concurrency", type=int, default=5, help="Number of concurrent worker threads (default: 5)")
    parser.add_argument("--json", action="store_true", help="Output raw JSON response (for single text)")
    parser.add_argument("--benchmark", action="store_true", help="Run benchmark with sample financial texts")
    parser.add_argument("--count", type=int, default=10, help="Number of benchmark iterations (default: 10)")
    parser.add_argument("--health", action="store_true", help="Check server health status")
    args = parser.parse_args()

    client = FinBERTRemoteClient(endpoint_url=args.url)

    # Health check
    if args.health:
        health_info = client.check_health()
        print(json.dumps(health_info, indent=2))
        return

    # Process input file (Excel or CSV)
    if args.input_file:
        client.process_file(
            input_path=args.input_file,
            text_col=args.text_col,
            output_path=args.output_file,
            concurrency=args.concurrency,
        )
        return

    # Single text from arguments
    if args.text:
        res = client.predict(args.text)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(format_prediction_result(res))
        return

    # Benchmark test
    if args.benchmark:
        sample_texts = [
            "Payment of USD 5,000 for INVOICE-2024-9988 to ACME Corp",
            "Transfer EUR 1,250,000.00 to Deutsche Bank AG Frankfurt under LC/HDFC/2026/001",
            "Remittance ref /INV/98765/PO/44321 favoring Standard Chartered Bank Singapore",
            "Beneficiary: Reliance Industries Limited Account: 00012345678901 IFSC: SBIN0001234",
            "Ocean Bill of Lading MAEU123456789 issued by Maersk Line for shipment to Rotterdam",
        ] * (args.count // 5 + 1)
        texts_to_run = sample_texts[: args.count]

        print(f"\n🚀 Running benchmark on {len(texts_to_run)} requests with concurrency {args.concurrency}...")
        results, summary = client.predict_batch_concurrent(texts_to_run, max_workers=args.concurrency)
        print("\n📊 Benchmark Summary:")
        print(json.dumps(summary, indent=2))
        return

    # Interactive CLI mode
    print("\n" + "=" * 60)
    print(" FinBERT Remote Prediction Client - Interactive Mode")
    print(f" Target Endpoint: {args.url}")
    print(" Type your sentence and press Enter (or 'q' / 'exit' to quit)")
    print("=" * 60 + "\n")

    # Verify server first
    health = client.check_health()
    if health.get("status") != "healthy":
        print(f"⚠️ Warning: Health check returned {health}")
    else:
        print(f"✅ Connected to server ({health.get('latency_ms')} ms health check)\n")

    while True:
        try:
            user_input = input("Enter text > ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("q", "quit", "exit"):
                print("Exiting.")
                break

            result = client.predict(user_input)
            if args.json:
                print(json.dumps(result, indent=2))
            else:
                print(format_prediction_result(result))
            print()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            break


if __name__ == "__main__":
    main()
