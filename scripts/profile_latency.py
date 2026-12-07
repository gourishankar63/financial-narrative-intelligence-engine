#!/usr/bin/env python3
"""
FinBERT Kubernetes & Remote Latency Profiler & Root-Cause Diagnostic Tool.

This tool dissects the end-to-end latency of FinBERT deployments across:
1. DNS Resolution & TCP/TLS Handshake
2. Kubernetes Ingress / Proxy / Gateway TTFB Overhead
3. Baseline Network RTT (/health vs /predict)
4. HTTP Connection Pooling (Keep-Alive vs Fresh TCP Handshake)
5. Server-Side Execution Breakdown (Normalization, ONNX Inference, Regex Rules, Postprocessing)
6. Payload Length Scaling (Short, Medium, Long texts)
7. Concurrency & Load Stress (p50, p90, p95, p99) to detect K8s CPU Throttling / Pod Starvation
8. In-Process Python Profiling (for local or container-level debugging)

Usage:
    # Full end-to-end diagnostic suite against deployed endpoint:
    python scripts/profile_latency.py --url http://localhost:8000

    # Quick summary test:
    python scripts/profile_latency.py --quick

    # Concurrency / K8s CPU throttling stress test:
    python scripts/profile_latency.py --concurrency-test --max-concurrency 10

    # In-process local model pipeline micro-benchmark (no HTTP):
    python scripts/profile_latency.py --local-profile
"""

import argparse
import json
import os
import socket
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

DEFAULT_ENDPOINT = "http://localhost:8000"

# Sample test payloads of varying realistic sizes and financial structures
SAMPLE_PAYLOADS = {
    "tiny_20char": "Invoice INV-2024-9988",
    "short_80char": "Payment of USD 5,000 for INVOICE-2024-9988 to ACME Corp at Standard Chartered",
    "medium_250char": (
        "Remittance ref /INV/98765/PO/44321 favoring Standard Chartered Bank Singapore "
        "Beneficiary: Reliance Industries Limited Account: 00012345678901 IFSC: SBIN0001234 "
        "Transfer EUR 1,250,000.00 under Letter of Credit LC/HDFC/2026/001 value date 2026-03-31"
    ),
    "long_750char": (
        "MT700 ISSUE OF A DOCUMENTARY CREDIT. 27: SEQUENCE OF TOTAL 1/1. 40A: FORM OF DOC CREDIT IRREVOCABLE. "
        "20: DOC CREDIT NUMBER LC/HDFC/2026/001. 31C: DATE OF ISSUE 260315. 45A: DESCRIPTION OF GOODS AND SERVICES "
        "SUPPLY OF 500 MT HIGH GRADE STEEL PIPES AS PER CONTRACT REF VGSM-25/005 AND COMMERCIAL INVOICE PI-31003. "
        "PORT OF LOADING: PORT OF KARACHI. PORT OF DISCHARGE: PORT OF ROTTERDAM. SHIPMENT VIA VESSEL EVER GIVEN IMO 9811000. "
        "46A: DOCUMENTS REQUIRED: 1. SIGNED COMMERCIAL INVOICES IN 3 ORIGINALS. 2. FULL SET OF CLEAN ON BOARD OCEAN BILL OF LADING "
        "ISSUED TO ORDER OF STANDARD CHARTERED BANK SINGAPORE MARKED FREIGHT PREPAID. NOTIFY PARTY: RELIANCE INDUSTRIES LIMITED. "
        "TEL: +91 9004223254. 47A: ADDITIONAL CONDITIONS: ALL BANK CHARGES OUTSIDE ISSUING BANK ARE FOR BENEFICIARY ACCOUNT."
    ),
    "large_1800char": (
        "UNSTRUCTURED REMITTANCE AND TRADE SETTLEMENT TELEMETRY /INV/2026/009182 /PO/991823 /CTR/VGSM-25/005 "
        "ORDERING CUSTOMER: TATA CONSULTANCY SERVICES LTD, BOMBAY HOUSE 24 HOMI MODY STREET MUMBAI MH 400001 IN. "
        "ACCOUNT: 00012345678901 IFSC: SBIN0001234 PAN: AAACR4849K. "
        "BENEFICIARY CUSTOMER: DEUTSCHE BANK AG FRANKFURT TAUNUSANLAGE 12 60325 FRANKFURT AM MAIN GERMANY "
        "IBAN: DE89370400440532013000 BIC: DEUTDEDDFXX. "
        "PAYMENT DETAILS: PAYMENT FOR AIR WAYBILL SHIPMENT AWB-023-12345678 AND OCEAN BILL OF LADING MAEU123456789. "
        "CONTAINER NOS: MSCU1234567, CSQU3054383, TGHU0123456. "
        "COMMODITY: 22 NOS TOSHIBA BRAND ELEVATORS AND 1,250 KG INDUSTRIAL SENSORS. "
        "TOTAL AMOUNT: USD 1,450,250.75 (SAY ONE MILLION FOUR HUNDRED FIFTY THOUSAND TWO HUNDRED FIFTY DOLLARS AND SEVENTY FIVE CENTS). "
        "SETTLEMENT VIA FEDWIRE / CHIPS / SWIFT MT103 / ISO 20022 PAIN.001.001.09 MESSAGE. "
        "SANCTIONS SCREENING CLEARANCE: NO OFAC/EU MATCH DETECTED. COMPLIANCE AUDIT ID AUD-2026-9901 MAKER: john.doe_1 CHECKER: approval_99. "
    )
    * 2,
}


def print_banner(title: str):
    """Print formatted section header."""
    print("\n" + "=" * 78)
    print(f"  {title}")
    print("=" * 78)


def measure_tcp_tls_latency(hostname: str, port: int = 80, is_https: bool = False) -> Dict[str, float]:
    """Measure raw DNS lookup, TCP socket connect, and optional TLS handshake time."""
    results = {}

    # DNS Lookup
    t0 = time.perf_counter()
    try:
        ip_addr = socket.gethostbyname(hostname)
        results["dns_lookup_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        results["resolved_ip"] = ip_addr
    except Exception as e:
        results["dns_lookup_ms"] = -1.0
        results["dns_error"] = str(e)
        return results

    # TCP Connect
    t0 = time.perf_counter()
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5.0)
    try:
        sock.connect((ip_addr, port))
        results["tcp_connect_ms"] = round((time.perf_counter() - t0) * 1000, 2)
    except Exception as e:
        results["tcp_connect_ms"] = -1.0
        results["tcp_error"] = str(e)
        sock.close()
        return results

    # TLS Handshake (if HTTPS)
    if is_https:
        import ssl

        context = ssl.create_default_context()
        t0 = time.perf_counter()
        try:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                results["tls_handshake_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        except Exception as e:
            results["tls_handshake_ms"] = -1.0
            results["tls_error"] = str(e)
    else:
        sock.close()

    return results


class LatencyProfiler:
    """Profiles latency breakdown between Network, Ingress, ASGI, and ML Pipeline."""

    def __init__(self, base_url: str = DEFAULT_ENDPOINT):
        self.base_url = base_url.rstrip("/")
        self.parsed = urlparse(self.base_url)
        self.hostname = self.parsed.hostname or "localhost"
        self.port = self.parsed.port or (443 if self.parsed.scheme == "https" else 80)
        self.is_https = self.parsed.scheme == "https"
        self.health_url = f"{self.base_url}/health"
        self.predict_url = f"{self.base_url}/predict"

        # Session with Keep-Alive connection pooling
        self.session = requests.Session()
        retry = Retry(total=2, backoff_factor=0.2, status_forcelist=[502, 503, 504])
        adapter = HTTPAdapter(pool_connections=20, pool_maxsize=50, max_retries=retry)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def test_layer1_network_primitives(self) -> Dict[str, Any]:
        """Test Layer 1: DNS, TCP, and TLS primitives."""
        print_banner("1. NETWORK & TRANSPORT LAYER PRIMITIVES (DNS / TCP / TLS)")
        print(f"Target Host: {self.hostname}:{self.port} ({'HTTPS' if self.is_https else 'HTTP'})")

        raw_metrics = measure_tcp_tls_latency(self.hostname, self.port, self.is_https)
        print(
            f"  • DNS Resolution Time : {raw_metrics.get('dns_lookup_ms')} ms (Resolved IP: {raw_metrics.get('resolved_ip')})"
        )
        print(f"  • TCP 3-Way Handshake : {raw_metrics.get('tcp_connect_ms')} ms")
        if self.is_https:
            print(f"  • TLS Handshake Time  : {raw_metrics.get('tls_handshake_ms')} ms")

        return raw_metrics

    def test_layer2_baseline_http_overhead(self, count: int = 5) -> Dict[str, Any]:
        """Test Layer 2: Baseline HTTP ping latency against /health (zero ML computation)."""
        print_banner("2. BASELINE INGRESS & HTTP ROUND-TRIP (/health - ZERO ML OVERHEAD)")
        print(f"Sending {count} requests to /health to establish network round-trip floor...\n")

        latencies = []
        for i in range(count):
            t0 = time.perf_counter()
            resp = self.session.get(self.health_url, timeout=5.0)
            elapsed_ms = (time.perf_counter() - t0) * 1000
            latencies.append(elapsed_ms)
            server_proc_hdr = resp.headers.get("X-Process-Time-Ms", "N/A")
            print(
                f"  [{i + 1}/{count}] Status: {resp.status_code} | Total RTT: {elapsed_ms:6.2f} ms | Server Header: {server_proc_hdr} ms"
            )

        avg_health_rtt = statistics.mean(latencies)
        min_health_rtt = min(latencies)
        p50_health_rtt = statistics.median(latencies)

        print(f"\n  Baseline Network RTT Floor (Keep-Alive):")
        print(f"  • Avg : {avg_health_rtt:.2f} ms")
        print(f"  • Min : {min_health_rtt:.2f} ms")
        print(f"  • p50 : {p50_health_rtt:.2f} ms")

        return {
            "avg_ms": round(avg_health_rtt, 2),
            "min_ms": round(min_health_rtt, 2),
            "p50_ms": round(p50_health_rtt, 2),
            "all_ms": [round(x, 2) for x in latencies],
        }

    def test_layer3_connection_pooling_impact(self, count: int = 5) -> Dict[str, Any]:
        """Compare Keep-Alive connection reuse vs opening a fresh TCP connection each request."""
        print_banner("3. HTTP CONNECTION REUSE PENALTY (Keep-Alive vs Fresh TCP Connections)")
        print("Measuring penalty incurred when clients DO NOT use connection pooling...\n")

        # Fresh connection per request (requests.get/post without Session)
        fresh_times = []
        for i in range(count):
            t0 = time.perf_counter()
            requests.get(self.health_url, timeout=5.0)
            fresh_times.append((time.perf_counter() - t0) * 1000)

        # Pooled connection reuse (requests.Session)
        pooled_times = []
        for i in range(count):
            t0 = time.perf_counter()
            self.session.get(self.health_url, timeout=5.0)
            pooled_times.append((time.perf_counter() - t0) * 1000)

        avg_fresh = statistics.mean(fresh_times)
        avg_pooled = statistics.mean(pooled_times)
        penalty = avg_fresh - avg_pooled

        print(f"  • Fresh TCP Connection Avg RTT : {avg_fresh:6.2f} ms (Creates new socket & TCP handshake)")
        print(f"  • Reused TCP Connection Avg RTT: {avg_pooled:6.2f} ms (Reuses persistent Keep-Alive socket)")
        print(
            f"  • TCP Handshake Penalty        : {penalty:+6.2f} ms per request ({((penalty) / avg_fresh) * 100:.1f}% wasted)"
        )

        return {
            "fresh_conn_avg_ms": round(avg_fresh, 2),
            "reused_conn_avg_ms": round(avg_pooled, 2),
            "handshake_penalty_ms": round(penalty, 2),
        }

    def test_layer4_single_predict_deep_dive(self) -> Dict[str, Any]:
        """Perform a single detailed predict request dissecting client vs server vs network latency."""
        print_banner("4. SINGLE INFERENCE PREDICTION LATENCY DECOMPOSITION (/predict)")
        sample_text = SAMPLE_PAYLOADS["short_80char"]
        payload = {"text": sample_text}

        print(f"Payload: '{sample_text}'\n")

        t0 = time.perf_counter()
        resp = self.session.post(self.predict_url, json=payload, timeout=10.0)
        client_rtt_ms = (time.perf_counter() - t0) * 1000

        data = resp.json() if resp.status_code == 200 else {}
        server_latency_data = data.get("latency", {})
        server_total_ms = (
            server_latency_data.get("total_ms")
            if isinstance(server_latency_data, dict)
            else (server_latency_data if isinstance(server_latency_data, (int, float)) else None)
        )
        breakdown_ms = server_latency_data.get("breakdown_ms", {}) if isinstance(server_latency_data, dict) else {}
        server_hdr_time = resp.headers.get("X-Process-Time-Ms")

        network_overhead_ms = (client_rtt_ms - server_total_ms) if server_total_ms is not None else None

        print(f"  HTTP Status Code            : {resp.status_code}")
        print(f"  Total Client E2E Latency    : {client_rtt_ms:6.2f} ms  [100.0%]")
        if server_total_ms is not None:
            srv_pct = (server_total_ms / client_rtt_ms) * 100
            net_pct = (network_overhead_ms / client_rtt_ms) * 100
            print(f"  ├── Server Processing Time  : {server_total_ms:6.2f} ms  [{srv_pct:5.1f}% of total]")
            if breakdown_ms:
                for k, v in breakdown_ms.items():
                    print(f"  │   ├── {k:<23}: {v:6.2f} ms")
            print(f"  └── Network & Ingress Wait  : {network_overhead_ms:6.2f} ms  [{net_pct:5.1f}% of total]")

        if server_hdr_time:
            print(f"  ASGI Process Header         : {server_hdr_time} ms")

        return {
            "client_rtt_ms": round(client_rtt_ms, 2),
            "server_total_ms": server_total_ms,
            "network_overhead_ms": round(network_overhead_ms, 2) if network_overhead_ms else None,
            "breakdown_ms": breakdown_ms,
            "entities_found": len(data.get("entities", [])),
        }

    def test_layer5_payload_scaling(self) -> Dict[str, Any]:
        """Measure how latency scales across different payload sizes."""
        print_banner("5. PAYLOAD LENGTH SCALING ANALYSIS")
        print(
            f"{'Payload Size':<18} | {'Chars':<6} | {'Client RTT':<11} | {'Server Total':<13} | {'Network Overhead':<16}"
        )
        print("-" * 75)

        results = {}
        for name, text in SAMPLE_PAYLOADS.items():
            payload = {"text": text}
            t0 = time.perf_counter()
            resp = self.session.post(self.predict_url, json=payload, timeout=15.0)
            client_ms = (time.perf_counter() - t0) * 1000

            data = resp.json() if resp.status_code == 200 else {}
            srv_data = data.get("latency", {})
            srv_ms = srv_data.get("total_ms") if isinstance(srv_data, dict) else None
            net_ms = (client_ms - srv_ms) if srv_ms else None

            srv_str = f"{srv_ms:.2f} ms" if srv_ms else "N/A"
            net_str = f"{net_ms:.2f} ms" if net_ms else "N/A"

            print(f"{name:<18} | {len(text):<6} | {client_ms:8.2f} ms | {srv_str:<13} | {net_str:<16}")
            results[name] = {
                "chars": len(text),
                "client_ms": round(client_ms, 2),
                "server_ms": srv_ms,
                "network_ms": round(net_ms, 2) if net_ms else None,
            }

        return results

    def test_layer6_concurrency_stress(
        self, concurrency_levels: List[int] = [1, 2, 5, 10], requests_per_level: int = 10
    ) -> Dict[str, Any]:
        """Test throughput and latency under concurrency to detect K8s CPU throttling / worker starvation."""
        print_banner("6. CONCURRENCY & KUBERNETES CPU THROTTLING STRESS TEST")
        print(f"Running {requests_per_level} requests across concurrency levels: {concurrency_levels}...\n")

        test_payload = {"text": SAMPLE_PAYLOADS["short_80char"]}
        summary_by_c = {}

        print(
            f"{'Concurrency':<12} | {'Throughput':<14} | {'Avg (ms)':<9} | {'p50 (ms)':<9} | {'p90 (ms)':<9} | {'p99 (ms)':<9} | {'Server Avg':<10}"
        )
        print("-" * 88)

        for c in concurrency_levels:
            latencies = []
            server_latencies = []
            t_start = time.perf_counter()

            def _req():
                t0 = time.perf_counter()
                try:
                    r = self.session.post(self.predict_url, json=test_payload, timeout=20.0)
                    elapsed = (time.perf_counter() - t0) * 1000
                    if r.status_code == 200:
                        d = r.json()
                        s_lat = d.get("latency", {}).get("total_ms") if isinstance(d.get("latency"), dict) else None
                        return True, elapsed, s_lat
                    return False, elapsed, None
                except Exception:
                    return False, (time.perf_counter() - t0) * 1000, None

            with ThreadPoolExecutor(max_workers=c) as pool:
                futures = [pool.submit(_req) for _ in range(requests_per_level)]
                for f in as_completed(futures):
                    ok, lat, s_lat = f.result()
                    if ok:
                        latencies.append(lat)
                        if s_lat:
                            server_latencies.append(s_lat)

            wall_time = time.perf_counter() - t_start
            rps = len(latencies) / wall_time if wall_time > 0 else 0.0

            if latencies:
                latencies_sorted = sorted(latencies)
                p50 = statistics.median(latencies_sorted)
                p90 = latencies_sorted[int(len(latencies_sorted) * 0.9)]
                p99 = latencies_sorted[int(len(latencies_sorted) * 0.99)]
                avg_l = statistics.mean(latencies_sorted)
                s_avg = statistics.mean(server_latencies) if server_latencies else None
                s_avg_str = f"{s_avg:.1f} ms" if s_avg else "N/A"

                print(
                    f"c = {c:<8} | {rps:8.2f} req/s | {avg_l:7.1f} | {p50:7.1f} | {p90:7.1f} | {p99:7.1f} | {s_avg_str:<10}"
                )

                summary_by_c[f"c_{c}"] = {
                    "concurrency": c,
                    "rps": round(rps, 2),
                    "avg_ms": round(avg_l, 2),
                    "p50_ms": round(p50, 2),
                    "p90_ms": round(p90, 2),
                    "p99_ms": round(p99, 2),
                    "server_avg_ms": round(s_avg, 2) if s_avg else None,
                }

        return summary_by_c

    def run_full_diagnostics(self) -> None:
        """Run all diagnostic layers and synthesize an executive root-cause report."""
        t_diag_start = time.perf_counter()

        net_prim = self.test_layer1_network_primitives()
        base_http = self.test_layer2_baseline_http_overhead(count=5)
        conn_pool = self.test_layer3_connection_pooling_impact(count=5)
        single_pred = self.test_layer4_single_predict_deep_dive()
        scaling = self.test_layer5_payload_scaling()
        concurrency = self.test_layer6_concurrency_stress(concurrency_levels=[1, 2, 5, 10], requests_per_level=10)

        # Executive Root Cause Synthesis
        print_banner("7. EXECUTIVE ROOT-CAUSE DEDUCTION & RECOMMENDATIONS")

        client_rtt = single_pred.get("client_rtt_ms", 1.0)
        server_time = single_pred.get("server_total_ms") or 0.0
        net_overhead = single_pred.get("network_overhead_ms") or (client_rtt - server_time)
        net_pct = (net_overhead / client_rtt) * 100 if client_rtt > 0 else 0

        print(f"\n📊 PRIMARY LATENCY CONTRIBUTORS SUMMARY:")
        print(f"  • Total E2E Latency (Client) : {client_rtt:.2f} ms")
        print(f"  • Network & Ingress Overhead : {net_overhead:.2f} ms ({net_pct:.1f}% of total latency)")
        print(f"  • Server Inference & Rules   : {server_time:.2f} ms ({100 - net_pct:.1f}% of total latency)")

        print("\n🔍 DEDUCTIONS & DIAGNOSIS:")

        # Deduction 1: Network / WAN vs Ingress
        if net_pct > 70.0:
            print(f"  ❌ [CRITICAL] {net_pct:.1f}% of your latency is NOT in FinBERT or Python!")
            print(
                f"     It is caused by WAN/Network round-trip to the Kubernetes Ingress ({net_overhead:.1f} ms vs {server_time:.1f} ms inference)."
            )
            print("     → When another pod inside the same Kubernetes cluster calls the internal Service")
            print(
                "       (e.g., http://finbert-service.default.svc.cluster.local:8000), network overhead will drop from ~500ms to < 2ms."
            )
            print(
                "     → External clients MUST use persistent HTTP Keep-Alive connection pooling (requests.Session) to avoid 100-300ms TCP handshakes."
            )
        else:
            print(f"  ✅ Network overhead is well-proportioned ({net_pct:.1f}%). Most time is spent on the server.")

        # Deduction 2: Server-side breakdown
        breakdown = single_pred.get("breakdown_ms", {})
        if breakdown:
            print("\n  📦 SERVER-SIDE COMPONENT BREAKDOWN:")
            for comp, ms in breakdown.items():
                comp_pct = (ms / server_time) * 100 if server_time > 0 else 0
                print(f"     - {comp:<22}: {ms:5.2f} ms ({comp_pct:4.1f}%)")
        else:
            print("\n  ℹ️ Server did not report sub-stage breakdown. (Update app.py to return granular timings).")

        # Deduction 3: Concurrency & CPU Throttling
        c1 = concurrency.get("c_1", {}).get("avg_ms", 1.0)
        c10 = concurrency.get("c_10", {}).get("avg_ms", 1.0)
        if c10 > c1 * 3.0:
            print(f"\n  ⚠️ [WARNING] Concurrency Degradation Detected (c=1: {c1:.1f} ms → c=10: {c10:.1f} ms):")
            print("     → Indicates Kubernetes CPU limit throttling (CFS quota) or single Uvicorn worker bottleneck.")
            print("     → Recommendations:")
            print(
                "       1. In K8s deployment: increase `resources.limits.cpu` or remove CPU limits to prevent CFS throttling."
            )
            print("       2. Increase replica count (HPA) or configure Uvicorn workers appropriately.")
            print("       3. Set ONNX `sess_options.intra_op_num_threads` equal to physical CPU cores per pod.")

        print("\n" + "=" * 78)
        print(f"Diagnostics completed in {time.perf_counter() - t_diag_start:.2f} seconds.")
        print("=" * 78 + "\n")


def profile_local_pipeline_in_process(count: int = 10) -> None:
    """Run in-process microsecond profiling directly on FinbertPredictor without network."""
    print_banner("IN-PROCESS LOCAL PIPELINE MICRO-PROFILING (predict.py)")
    print("Importing FinbertPredictor and warming up ONNX model...\n")

    try:
        from processing.normalizer import TextNormalizer
        from predict import FinbertPredictor

        predictor = FinbertPredictor()
    except Exception as e:
        print(f"❌ Failed to import/load FinbertPredictor locally: {e}")
        return

    sample_text = SAMPLE_PAYLOADS["medium_250char"]

    # Warmup
    for _ in range(3):
        predictor.predict_pipeline([sample_text])

    norm_times = []
    ml_times = []
    regex_times = []
    post_times = []
    total_times = []

    print(f"Profiling {count} iterations on medium payload ({len(sample_text)} chars)...")

    for _ in range(count):
        t0 = time.perf_counter()
        normalizers = [TextNormalizer(sample_text)]
        norm_texts = [n.normalized_text for n in normalizers]
        t1 = time.perf_counter()

        batch_ml_preds = predictor.ner(norm_texts, batch_size=1)
        t2 = time.perf_counter()

        custom_preds = predictor.extract_custom_patterns(sample_text, normalizer=normalizers[0])
        t3 = time.perf_counter()

        res = predictor.postprocess(
            batch_ml_preds[0], sample_text, custom_preds=custom_preds, normalizer=normalizers[0]
        )
        t4 = time.perf_counter()

        norm_times.append((t1 - t0) * 1000)
        ml_times.append((t2 - t1) * 1000)
        regex_times.append((t3 - t2) * 1000)
        post_times.append((t4 - t3) * 1000)
        total_times.append((t4 - t0) * 1000)

    avg_total = statistics.mean(total_times)
    avg_norm = statistics.mean(norm_times)
    avg_ml = statistics.mean(ml_times)
    avg_regex = statistics.mean(regex_times)
    avg_post = statistics.mean(post_times)

    print("\n📊 LOCAL PIPELINE STAGE PROFILE RESULTS (Averages over 10 runs):")
    print(f"  • Stage 1: Text Normalization : {avg_norm:6.2f} ms ({(avg_norm / avg_total) * 100:4.1f}%)")
    print(f"  • Stage 2: Tokenizer + ONNX ML: {avg_ml:6.2f} ms ({(avg_ml / avg_total) * 100:4.1f}%)")
    print(f"  • Stage 3: Regex Rule Engine  : {avg_regex:6.2f} ms ({(avg_regex / avg_total) * 100:4.1f}%)")
    print(f"  • Stage 4: Postprocessing     : {avg_post:6.2f} ms ({(avg_post / avg_total) * 100:4.1f}%)")
    print(f"  ------------------------------------------------")
    print(f"  • TOTAL INFERENCE PIPELINE    : {avg_total:6.2f} ms [100.0%]")
    print(f"  • Extracted Entities Count    : {len(res)}")


def main():
    parser = argparse.ArgumentParser(description="FinBERT Latency & Kubernetes Diagnostic Profiler")
    parser.add_argument("--url", default=DEFAULT_ENDPOINT, help=f"Target service URL (default: {DEFAULT_ENDPOINT})")
    parser.add_argument("--quick", action="store_true", help="Run quick single-shot latency breakdown test")
    parser.add_argument("--concurrency-test", action="store_true", help="Run concurrency & CPU throttling test only")
    parser.add_argument("--max-concurrency", type=int, default=10, help="Max concurrency level for stress test")
    parser.add_argument(
        "--local-profile", action="store_true", help="Run in-process local pipeline profile without HTTP"
    )
    args = parser.parse_args()

    if args.local_profile:
        profile_local_pipeline_in_process()
        return

    profiler = LatencyProfiler(base_url=args.url)

    if args.quick:
        profiler.test_layer1_network_primitives()
        profiler.test_layer2_baseline_http_overhead(count=3)
        profiler.test_layer4_single_predict_deep_dive()
        return

    if args.concurrency_test:
        c_levels = [1, 2, 4, 8, args.max_concurrency]
        profiler.test_layer6_concurrency_stress(concurrency_levels=c_levels, requests_per_level=15)
        return

    # Run full comprehensive diagnostic suite
    profiler.run_full_diagnostics()


if __name__ == "__main__":
    main()
