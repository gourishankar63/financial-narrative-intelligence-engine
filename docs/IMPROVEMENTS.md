# FinBERT Model & System Improvements

This document tracks planned and proposed architecture, modeling, and latency improvements for the FinBERT NER and Information Extraction engine.

---

## 1. Latency Optimization: Benchmark & Adopt DeBERTa-v3 XSmall

### Objective
Drastically reduce per-request inference latency, CPU utilization, and memory footprint in production environments by evaluating and adopting a lightweight **DeBERTa-v3 XSmall** backbone.

### Context & Motivation
- **Current Production Model vs Base Model**:
  - The currently deployed inference engine runs `deberta_v3_small_ner_v2_onnx`, which is an already fine-tuned downstream NER checkpoint.
  - The underlying foundation base model architecture is `microsoft/deberta-v3-small` (~44M parameters).
  - While accurate, real-time banking transaction screening pipelines (e.g., AML screening, sanctions gateway, instant payments) demand sub-15ms p99 latency SLAs on standard x86 CPU hardware.
- **Why DeBERTa-v3 XSmall**:
  - **Parameter Footprint**: Contains ~22M parameters (roughly half the size of the Small base model), significantly reducing floating-point operations (FLOPs) per forward pass.
  - **Latency Reduction**: Estimated 40–55% lower CPU inference latency compared to DeBERTa-v3 Small.
  - **Memory Efficiency**: Smaller memory bandwidth requirements and faster cold-start times when spawning container replicas or worker threads in air-gapped / on-premise environments.

### Implementation Plan
1. **Fine-Tuning**:
   - Train a token classification head on `microsoft/deberta-v3-xsmall` using the FinBERT banking dataset and BIO tagging schema.
2. **ONNX Export & Optimization**:
   - Export the fine-tuned model via Hugging Face Optimum to ONNX graph format.
   - Apply ONNX Runtime graph optimizations (`ORT_ENABLE_ALL`) for CPU acceleration.
3. **Benchmarking & Validation**:
   - Profile p50, p95, and p99 inference latency using `scripts/profile_latency.py`.
   - Measure entity-level Precision, Recall, and F1 across core entities (`PERSON`, `ORG`, `GOODS`, `VESSEL`, etc.) using `scripts/compare_models.py`.
   - Verify that deterministic high-precision regex overrides (`Priority.HIGH`) maintain zero false-positives regardless of backbone size.

---

## 2. Domain Adaptation: Continual MLM Pretraining on Real Banking Telemetry

### Objective
Deepen the transformer encoder's contextual understanding of real-world banking telemetry by performing **Masked Language Modeling (MLM)** pretraining on unannotated financial messaging corpora before fine-tuning.

### Context & Motivation
- **Idiosyncratic Domain Text**: Real-world financial feeds differ drastically from standard open-domain pretraining text:
  - **ISO 20022 Remittance (`RmtInf/Ustrd`)**: High density of slash-tagged remittance references (`/INV/`, `/PO/`, `/ROC/`, `/CTR/`, `/CN/`), noisy delimiters, concatenated alphanumeric IDs, and free-form unstructured text.
  - **SWIFT MT700 Field 45A / 46A / 47A**: Legacy trade finance telemetry featuring 100% uppercase characters, custom contract separators (`-`, `/`, `+`), dense abbreviations (e.g., `CIF`, `FOB`, `BL`, `AWB`, `LC`), and complex goods descriptions (chemicals, machinery parts, commodities).
- **Why MLM on Real Data**:
  - Continual domain-adaptive pretraining on raw, unannotated banking narratives allows the model's self-attention layers to internalize financial token distributions, syntax structures, and delimiter transitions.
  - Substantially improves downstream NER token classification accuracy, boundary detection, and entity disambiguation on messy, out-of-distribution trade narratives.

### Implementation Plan
1. **Data Ingestion & Hygiene**:
   - Aggregate unannotated historical banking telemetry: real/anonymized ISO 20022 unstructured remittance streams, SWIFT MT700 Fields 20/21/45A/46A/47A trade finance text, and messy payment screening datasets.
   - Clean synthetic formatting artifacts while preserving domain-critical punctuation (`/`, `-`, `+`, `#`, `:`).
2. **MLM Training Strategy & Best Perplexity Checkpointing**:
   - Start continual domain pretraining from the foundation base model (`microsoft/deberta-v3-small` base checkpoint, rather than the downstream fine-tuned NER checkpoint) using Hugging Face `DataCollatorForLanguageModeling` with standard 15% masking probability.
   - Utilize whole-word or token-level masking tailored for alphanumeric trade sequences and banking terms.
   - Track evaluation perplexity on held-out ISO 20022 and MT700 validation splits; checkpoint and retain the model weights achieving the best (lowest) perplexity across training epochs.
3. **Downstream Fine-Tuning & Regression Testing**:
   - Fine-tune token classification heads on the MLM-adapted checkpoint.
   - Run regression test suite (`scripts/compare_models.py` and `tests/test_regression.py`) to measure performance gains on messy free-text benchmarks.
