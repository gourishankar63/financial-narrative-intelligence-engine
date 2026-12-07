# FinBERT API Reference

The FinBERT extraction engine exposes a high-performance REST API built with **FastAPI** and served by **Uvicorn** on port `8000`.

---

## 1. Overview & Service Features

- **Protocol**: HTTP/1.1 REST over JSON.
- **Dynamic Micro-Batching**: Single-request endpoints and batch endpoints feed into internal worker queues to maximize CPU inference efficiency without manual client-side grouping.
- **Observability**: Every response includes W3C `Server-Timing` headers breaking down execution time across each pipeline phase.

---

## 2. Endpoints

### 2.1 Health Check

Verifies that the service is running and ready to accept traffic.

- **Method**: `GET`
- **Path**: `/health` (or `/`)
- **Response**:
  ```json
  {
    "status": "running"
  }
  ```

---

### 2.2 Single Prediction (`POST /predict`)

Extracts entities from a single input string.

- **Method**: `POST`
- **Path**: `/predict`
- **Headers**: `Content-Type: application/json`
- **Request Body**:
  ```json
  {
    "text": "Payment from Meridian Machinery GmbH to Rahul Sharma. Ref: /INV/INV-2026-9900 Amount: USD 50,000.00 Origin: Germany"
  }
  ```

- **Response Body**:
  ```json
  {
    "text": "Payment from Meridian Machinery GmbH to Rahul Sharma. Ref: /INV/INV-2026-9900 Amount: USD 50,000.00 Origin: Germany",
    "cleaned_text": "Payment from Meridian Machinery GmbH to Rahul Sharma. Ref: /INV/INV-2026-9900 Amount: USD 50,000.00 Origin: Germany",
    "entities": [
      {
        "entity": "ORG",
        "value": "Meridian Machinery GmbH",
        "confidence": 0.985,
        "start": 13,
        "end": 36
      },
      {
        "entity": "NAME",
        "value": "Rahul Sharma",
        "confidence": 0.992,
        "start": 40,
        "end": 52
      },
      {
        "entity": "ID",
        "value": "/INV/INV-2026-9900",
        "sub_type": "COMMERCIAL_INVOICE",
        "confidence": 1.0,
        "start": 59,
        "end": 77
      },
      {
        "entity": "AMOUNT",
        "value": "USD 50,000.00",
        "confidence": 1.0,
        "start": 86,
        "end": 99
      },
      {
        "entity": "COUNTRY",
        "value": "Germany",
        "sub_type": "COUNTRY",
        "confidence": 1.0,
        "start": 108,
        "end": 115
      }
    ],
    "latency": {
      "total_ms": 14.85,
      "breakdown_ms": {
        "normalization_ms": 0.1,
        "ml_inference_ms": 11.2,
        "regex_patterns_ms": 2.1,
        "postprocess_ms": 1.45,
        "total_pipeline_ms": 14.85
      }
    }
  }
  ```

---

### 2.3 Batch Prediction (`POST /predict-batch`)

Processes a list of multiple text payloads concurrently using the continuous batching queue.

- **Method**: `POST`
- **Path**: `/predict-batch`
- **Request Body**:
  ```json
  {
    "texts": [
      "Goods: Rough Diamonds --- CIF Mundra Port",
      "Transfer to HDFCINBBXXX Account: 987654321012"
    ]
  }
  ```
- **Response**: Array of prediction objects corresponding to each input text.

---

## 3. APM & Observability Headers

For production monitoring via API gateways, load balancers, or APM tools (e.g. Datadog, Dynatrace, Prometheus), every `/predict` response includes standard HTTP timing headers:

- **`X-Process-Time-Ms`**: Total wall-clock time spent processing the HTTP request.
- **`Server-Timing`**: Granular breakdown of internal pipeline stages:
  ```http
  Server-Timing: total;dur=14.85, norm;dur=0.10, ml;dur=11.20, regex;dur=2.10, post;dur=1.45
  ```
  - `norm`: Text cleaning and character offset indexing.
  - `ml`: Neural sequence model inference pass.
  - `regex`: Deterministic rule matching and checksum validation.
  - `post`: Conflict resolution and canonical label mapping.
