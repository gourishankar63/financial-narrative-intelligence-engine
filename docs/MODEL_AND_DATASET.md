# Model & Dataset Documentation

This document describes the neural machine learning model architecture and the synthetic training dataset generation pipeline used by FinBERT.

---

## 1. Model Architecture & Specifications

### 1.1 Model Details
- **Deployed Production Model**: `deberta_v3_small_ner_v2_onnx`
- **Foundation Base Architecture**: `microsoft/deberta-v3-small`
- **Model Type**: DeBERTa-v2 / DeBERTa-v3 (`DebertaV2ForTokenClassification`)
- **Execution Engine**: ONNX Runtime (`ORTModelForTokenClassification`) via Hugging Face Optimum with sequential execution and CPU thread pool optimizations.

### 1.2 Architectural Parameters
| Specification | Value | Notes |
| :--- | :--- | :--- |
| **Parameters** | ~44 Million | Balanced for high accuracy and CPU latency |
| **Hidden Layers** | 6 Layers | Compact depth optimized for CPU inference |
| **Hidden Size** | 768 | Representation vector dimension |
| **Attention Heads** | 12 Heads | Disentangled self-attention mechanism |
| **Max Sequence Length**| 512 Tokens | Accommodates dense MT700 and ISO 20022 payloads |
| **Vocabulary Size** | 128,100 | SentencePiece tokenizer (`spm.model`) |
| **Tagging Schema** | BIO (`B-`, `I-`, `O`) | 15 total classes (7 entities + B/I tags + Background `O`) |

### 1.3 Supported Model Entities
The model is specifically fine-tuned to extract **7 core unstructured entities** from free-text narratives:
1. **`PERSON`**: Individual names, authorized signatories, remitters, beneficiaries.
2. **`ORG`**: Corporate entities, financial institutions, manufacturers, shipping lines.
3. **`GOODS`**: Traded commodities, merchandise, raw materials, chemicals, industrial parts.
4. **`VESSEL`**: Maritime ships, cargo vessels, carriers in shipping manifests.
5. **`AIRCRAFT`**: Commercial cargo aircraft, air freight flight markers.
6. **`ADDRESS`**: Physical postal addresses, ports of loading/discharge, logistics berths.
7. **`REFERENCE`**: Narrative alphanumeric references, part numbers, unstructured contract references.

*(Structured identifiers, banking codes, and country lookups are handled by the rule engine and Rust lookup engine respectively).*

---

## 2. Dataset Generation Pipeline

### 2.1 Overview & Source
- **Primary Generator Engine**:
  - `generate_synthetic_data_v3.py` (Current generation engine)
  - `generate_synthetic_data_v2.py` / `generate_synthetic_data.py` (Baseline generation engines)
  - `clean_and_improve_dataset.py` (Dataset hygiene and label consistency filtering)

Financial messaging text (such as SWIFT MT700 trade finance messages and ISO 20022 remittance records) cannot be sourced directly from production feeds due to banking secrecy and privacy regulations (GDPR, banking secrecy acts). Therefore, FinBERT utilizes a **domain-specific synthetic telemetry generation engine** to produce massive, diverse, and realistic training corpora.

### 2.2 Data Generation Methodology
The synthetic telemetry generator synthesizes banking narratives through three coordinated layers:

```mermaid
flowchart TD
    MasterData["1. Curated Master Data\n• Real-world commodities & chemicals\n• Global corporate & bank names\n• Seaports, airports & logistics hubs\n• International personal names\n• Real-world vessel & aircraft names"] --> Engine
    
    Templates["2. Telemetry Templates\n• SWIFT MT700 Field 45A/46A formats\n• ISO 20022 RmtInf/Ustrd narratives\n• Commercial invoices & bills of lading\n• Payment instructions & wire transfers"] --> Engine["3. Synthetic Generation Engine\n(generate_synthetic_data_v3.py)"]
    
    Noise["4. Real-World Noise Injection\n• 100% all-caps legacy styling\n• Varied delimiters (-, /, +)\n• Mixed slash-tags (/INV/, /PO/)\n• Messy spacing & OCR artifacts"] --> Engine
    
    Engine --> Output["Generated Datasets\n(output_100k / output_v3)\n• Exact character offsets\n• Token-level BIO annotations"]
```

1. **Curated Master Dictionaries (`master_data/`)**:
   - Comprehensive trade dictionaries containing tens of thousands of authentic commodities (HS Chapters 1–97: agricultural goods, raw minerals, polymers, industrial machinery, chemicals).
   - Global entity registries: international banks, trading companies, manufacturers, logistics providers.
   - Maritime registries (vessel names) and aviation fleets.
   - Multilingual person names across diverse geographic jurisdictions.
2. **Telemetry Templates (`templates/`)**:
   - Modeled directly on authentic SWIFT MT700 Field 45A (Description of Goods and Services), Field 46A (Documents Required), and Field 47A (Additional Conditions).
   - ISO 20022 unstructured remittance streams (`RmtInf/Ustrd`) and payment clearing narratives.
3. **Realistic Noise & Telemetry Injection**:
   - Simulates real-world legacy banking feeds: 100% all-uppercase text, variable punctuation, trade reference separators (`-`, `/`, `+`), and messy concatenated tokens.
4. **Annotation Integrity & Token Alignment**:
   - Generates exact, drift-free character offsets and BIO token tags during synthesis, eliminating manual annotation error.
   - Evaluated and cleaned via `clean_and_improve_dataset.py` before model training.

### 2.3 Dataset Outputs & Scale
- Datasets generated from this engine (including `output_100k` and `output_v3`) provide 100,000+ richly annotated synthetic banking samples.
- Provides deep coverage of out-of-distribution commercial goods descriptions and trade references that general-purpose open-source NER models fail to recognize.
