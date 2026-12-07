# Financial Narrative Intelligence Engine (FinBERT NER)

A hybrid Named Entity Recognition (NER) and deterministic rule engine tailored for **Banking AML**, **Sanctions Screening**, and **Trade Finance Telemetry** (SWIFT MT700 and ISO 20022 messages).

It combines a CPU-first ONNX DeBERTa-v3 NER model with a precision-focused regex engine, algorithmic checksum validators, and a Rust Aho-Corasick country lookup library behind a FastAPI service.

---

## Key Capabilities

- **Hybrid Extraction Pipeline**: Fuses ML sequence labeling (`PERSON`, `ORG`, `GOODS`, `VESSEL`, `AIRCRAFT`, `ADDRESS`, `REFERENCE`) with deterministic regex rules and compiled geographic lookups.
- **Zero False-Positives Mandate**: Regex rules use strict prefix delimiters, hyphen-aware boundaries, anti-collision negative lookaheads, context-keyword gating, and programmatic checksum validators (Luhn, IBAN Mod-97, ISIN, ISO container check digits).
- **Canonical Label Mapping**: Normalizes model and regex outputs into standardized categories (`NAME`, `ORG`, `GOODS`, `ID`, `ADDRESS`, `COUNTRY`, `DATE`, `AMOUNT`, etc.) while preserving `sub_type` metadata.
- **Unicode-Safe Text Normalization**: Applies NFKC normalization and noise reduction while maintaining exact character offset mappings back to the original input text.
- **CPU-First ONNX Serving**: Runs on ONNX Runtime via FastAPI with continuous micro-batching and W3C `Server-Timing` observability headers.

---

## Repository Structure

```text
.
├── app.py                  # FastAPI server (/health, /predict, /predict-batch)
├── predict.py              # FinbertPredictor: normalization, ONNX NER, regex & lookup fusion
├── config.py               # Model path resolution (MODEL_PATH env var or local/container defaults)
├── processing/             # Text normalizer (normalizer.py) and canonical label mapper (mapper.py)
├── regex/                  # Deterministic regex label modules, registry, validators, and tests
├── lookup/                 # Python wrapper for the Rust country lookup engine
├── rust/                   # Rust Aho-Corasick country/ISO lookup library
├── labels/                 # Reference label lists and schema notes
├── scripts/                # Client, batch prediction, and latency profiling scripts
├── tests/                  # Unit and regression tests
├── docs/                   # Architecture, pipeline, API, and entity documentation
├── Dockerfile              # Multi-stage Rust + Python/uv container build
└── pyproject.toml          # Project metadata, dependencies (uv), ruff, and pytest config
```

---

## Quick Start

### Prerequisites

- Python `>=3.10, <3.13`
- [`uv`](https://docs.astral.sh/uv/) package manager
- ONNX model directory (set via `MODEL_PATH`, or defaults to `/app/model` if present)

### Install & Run Locally

```bash
# Install dependencies
uv sync

# Set path to your ONNX model directory
export MODEL_PATH=/path/to/model

# Start the API server
uv run uvicorn app:app --host 0.0.0.0 --port 8000
```

### Run with Docker

The [Dockerfile](Dockerfile) compiles the Rust lookup library, installs locked Python dependencies with `uv`, and downloads the Hugging Face model weights (`gourishankar023/finbert-freetext-ner-v4` by default):

```bash
docker build -t finbert-ner .
docker run -p 8000:8000 finbert-ner
```

---

## API Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/`, `/health` | Health check (`{"status": "running"}`) |
| `POST` | `/predict` | Single-text entity extraction with `latency` breakdown and `Server-Timing` header |
| `POST` | `/predict-batch` | Batch entity extraction (`{"texts": [...]}`) via continuous micro-batching |

Example request:

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Payment of USD 50,000.00 for INV-2026-001 via HDFCINBBXXX"}'
```

---

## Testing & Linting

```bash
# Run regex rule-engine tests
uvx --with pytest pytest regex/tests/test_all_labels.py -v

# Run unit tests for processing (normalizer & mapper)
uvx --with pytest pytest tests/test_normalizer.py tests/test_label_mapper.py -v

# Run linter
uvx ruff check regex app.py predict.py processing lookup
```

---

## Documentation

- [System Overview](docs/OVERVIEW.md)
- [Pipeline Architecture](docs/PIPELINE.md)
- [Supported Entities](docs/SUPPORTED_ENTITIES.md)
- [API Reference](docs/API_REFERENCE.md)
- [Model & Dataset](docs/MODEL_AND_DATASET.md)
- [Improvements & Roadmap](docs/IMPROVEMENTS.md)
