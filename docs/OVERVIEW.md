# FinBERT System Overview

## 1. What is FinBERT?
FinBERT is an enterprise Information Extraction and Named Entity Recognition (NER) system specifically tailored for **Banking AML (Anti-Money Laundering)**, **Sanctions Screening**, and **Trade Finance Telemetry**.

Financial transactions—such as SWIFT MT700 trade finance letters of credit and ISO 20022 remittance messages—frequently contain unstructured, noisy, and dense free text. FinBERT automatically detects, extracts, and standardizes critical entities (parties, companies, goods, banks, transaction IDs, trade documents, and locations) from these raw messages with a strict **Zero False-Positives** precision mandate.

---

## 2. Key Objectives & Principles
- **Zero False-Positives (100% Precision Target)**: In banking compliance and transaction routing, misidentifying standard English text as an entity can trigger erroneous compliance blocks or routing failures. Deterministic verification and strict context rules ensure high-confidence outputs.
- **Hybrid Extraction Approach**: Combines machine learning sequence labeling with rule-based pattern matching and compiled lookup tables to capture both flexible natural language and standardized structured identifiers.
- **Standardized Output Hierarchy**: Normalizes messy real-world variations into clean canonical categories (`NAME`, `ORG`, `GOODS`, `ID`, `ADDRESS`, `COUNTRY`, `DATE`, `AMOUNT`) while preserving precise `sub_type` metadata for downstream core-banking systems.
- **Stateless & Air-Gap Ready**: Runs as an independent microservice capable of operating completely offline in disconnected on-premise banking data centers or private cloud VPCs.

---

## 3. Technologies & Stack Used

| Component | Technology Used | Purpose |
| :--- | :--- | :--- |
| **Machine Learning Backbone** | Hugging Face Transformers & DeBERTa-v3 / FinBERT | Contextual understanding and token classification for unstructured entities (persons, goods, organizations). |
| **Inference Engine** | ONNX Runtime & Optimum | High-performance CPU-first model execution without requiring GPU hardware. |
| **Geographic Lookup** | Rust & Aho-Corasick Automaton (`libfinbert_lookup.so`) | Ultra-fast, word-boundary safe matching of 250+ countries, ISO codes, and translations. |
| **Deterministic Extraction** | Python Regex Engine & Algorithmic Validators | Exact format extraction with checksum validation (Luhn, IBAN Mod-97, ISIN, ISO container check digits). |
| **Text Normalization** | Unicode NFKC Normalizer | Cleaning noisy formatting (Unicode dashes, quotes, punctuation runs) with character offset preservation. |
| **API & Serving** | FastAPI & Uvicorn | Async HTTP REST service with dynamic micro-batch queuing and APM latency monitoring. |
| **Packaging & Build** | Docker & UV Package Manager | Reproducible, offline container builds with multi-stage compilation. |

---

## 4. Model & Training Dataset

### Model Used
- **Active Production Model**: `deberta_v3_small_ner_v2_onnx`
- **Foundation Base Architecture**: `microsoft/deberta-v3-small` (~44M parameters, 6 layers, 12 attention heads)
- **Execution**: Exported to ONNX graph format and executed via **ONNX Runtime** on CPU.
- **Tagging & Extraction Scope**: Fine-tuned using **BIO** tagging for 7 core unstructured narrative entities: `PERSON`, `ORG`, `GOODS`, `VESSEL`, `AIRCRAFT`, `ADDRESS`, and `REFERENCE`.

### Dataset Used
- **Source & Generation Pipeline**: Generated using a dedicated synthetic banking telemetry engine (scripts: `generate_synthetic_data_v3.py`, `clean_and_improve_dataset.py`).
- **Domain Focus**: Realistic simulation of trade finance documents, SWIFT MT700 (Field 45A Description of Goods, Field 46A Documents Required, Field 47A Conditions), and ISO 20022 `RmtInf/Ustrd` remittance narratives.
- **Methodology**: Combines extensive master dictionaries (commodities, international corporations, ports, shipping fleets) with telemetry templates and noise injection (all-caps legacy styling, slash-tags, trade reference delimiters) to produce 100k+ richly annotated training samples without exposing sensitive customer data.

For in-depth architectural and generation details, see [Model & Dataset Documentation](file:///home/gourishankar63/FinBERT/docs/MODEL_AND_DATASET.md).

---

## 5. Documentation Structure
The documentation in this folder is organized into the following guides:
- [Model & Dataset Documentation](file:///home/gourishankar63/FinBERT/docs/MODEL_AND_DATASET.md): Deep-dive into model specifications and the synthetic telemetry dataset generation engine.
- [Pipeline Architecture](file:///home/gourishankar63/FinBERT/docs/PIPELINE.md): Step-by-step walkthrough of how text flows through normalization, extraction, conflict resolution, and mapping.
- [Supported Entities](file:///home/gourishankar63/FinBERT/docs/SUPPORTED_ENTITIES.md): Comprehensive catalog of supported entity types and real-world banking telemetry formats.
- [API Reference](file:///home/gourishankar63/FinBERT/docs/API_REFERENCE.md): REST API endpoints, request/response formats, and continuous batching.
- [Improvements & Roadmap](file:///home/gourishankar63/FinBERT/docs/IMPROVEMENTS.md): Latency benchmarks (DeBERTa-v3 XSmall) and domain pretraining plans (MLM).
- [Deployment Guide](file:///home/gourishankar63/FinBERT/docs/DEPLOYMENT_GUIDE.md): CI/CD workflows, cluster operations, and operational scenario guide.
