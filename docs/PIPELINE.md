# FinBERT Extraction Pipeline

This document describes how text flows through the FinBERT system, from raw financial telemetry to structured, conflict-free entities.

---

## 1. High-Level Flow

The extraction pipeline uses a **hybrid multi-engine architecture**. Instead of relying purely on machine learning or purely on regex rules, it leverages the best tool for each specific type of data:

```mermaid
flowchart TD
    Input["Input Message\n(SWIFT MT700 / ISO 20022 / Remittance Text)"] --> Step1["Step 1: Normalization & Preprocessing\n(Clean Unicode noise & track character positions)"]
    
    Step1 --> BranchML["Branch A: Neural Model (ONNX)\nExtracts unstructured entities\n(Persons, Organizations, Goods, Vessels)"]
    Step1 --> BranchRegex["Branch B: Deterministic Rules\nExtracts structured identifiers\n(IBANs, Card numbers, Invoices, Tax IDs)"]
    Step1 --> BranchLookup["Branch C: Rust Country Engine\nExtracts geographic entities & codes\n(Countries, Demonyms, ISO codes)"]
    
    BranchML --> Step3["Step 3: Conflict Resolution\n(Prioritizes verified rules over ML predictions;\nresolves overlapping spans)"]
    BranchRegex --> Step3
    BranchLookup --> Step3
    
    Step3 --> Step4["Step 4: Canonical Label Mapping\n(Maps raw entity labels to standard categories\nand attaches sub_type metadata)"]
    
    Step4 --> Output["Final Extracted Entities\n(Value, Start, End, Entity, Sub-Type, Confidence)"]
```

---

## 2. Step 1: Text Preprocessing & Normalization

### What is Used
- **Unicode NFKC Normalization**: Resolves multi-byte Unicode variations into standard ASCII/Unicode equivalents.
- **Punctuation & Noise Reduction**: Normalizes repeated dashes, curly quotes, zero-width characters, and excessive whitespace.
- **Bijective Character Offset Mapping**: Maintains a coordinate map linking every character in the cleaned text back to its exact byte/character position in the original raw message.

### Why it Matters
Banking messages often contain copy-paste formatting artifacts or non-standard characters from legacy terminal displays. Normalization ensures that tokens are clean for model recognition, while offset mapping guarantees that highlight coordinates point back to the customer's unaltered raw payload.

---

## 3. Step 2: Multi-Engine Entity Extraction

The normalized message is processed simultaneously by three complementary engines:

### Engine A: Neural Sequence Model (Transformer / ONNX)
- **What is Used**: A fine-tuned DeBERTa-v3 / FinBERT token classification model running on ONNX Runtime.
- **Role**: Understands context, syntax, and narrative flow in unstructured text.
- **Target Entities**: Individual names (`PERSON`), corporate entities (`ORG`), commercial merchandise and commodities (`GOODS`), ships (`VESSEL`), airplanes (`AIRCRAFT`), and unstructured narrative references.

### Engine B: Deterministic Rule Engine
- **What is Used**: 43 specialized rule modules with algorithmic validators and context-keyword gating.
- **Role**: Deterministically extracts standardized, format-bound institutional numbers without hallucination.
- **Validation Features**:
  - Algorithmic checksum checks (Luhn algorithm for cards and IMEIs; ISO 13616 Mod-97 for IBANs; ISO 6166 Mod-10 for ISINs; ISO 6346 check digits for shipping containers).
  - Context windows requiring nearby banking terms (e.g., verifying `ACCOUNT` or `A/C` appears near raw account digits).
  - Support for standard banking syntax such as ISO 20022 slash-tags (`/INV/`, `/PO/`, `/ROC/`, `/LC/`).

### Engine C: Rust Country & Jurisdiction Engine
- **What is Used**: High-speed compiled Rust library utilizing the Aho-Corasick string-matching algorithm.
- **Role**: Instantaneous scanning for over 250 countries, territories, Alpha-2 and Alpha-3 codes, native language names, and demonyms.
- **Boundary Safety**: Prevents false positive substring matches (e.g., ensuring "Oman" is not mistakenly captured inside "Woman").

---

## 4. Step 3: Conflict Resolution & Priority Ranking

When different engines detect overlapping spans of text, a conflict resolution engine determines the winner using a strict priority hierarchy:

1. **High Priority (Checksums & Strict Slash-Tags)**: Algorithmic checks (IBANs, credit cards, container IDs) and ISO slash-tag syntax (`/INV/12345`) always win over machine learning guesses.
2. **Medium Priority (Machine Learning & Context Rules)**: Model predictions and context-verified rules compete on span length and confidence.
3. **Low Priority (Generic Fallbacks)**: Unadorned alphanumeric patterns yield to higher-priority engines.

Ties between overlapping spans are resolved by choosing the **longest span**, followed by the **highest confidence score**.

---

## 5. Step 4: Canonical Label Mapping

### What is Used
- Centralized mapping registry (`labels/mapper.py`).

### Standardized Output Categories
To provide client applications with a clean, unified integration interface, raw labels from the three engines are mapped into broad canonical categories:
- Individual names $\rightarrow$ `NAME`
- Company / institutional entities $\rightarrow$ `ORG`
- Traded products and commodities $\rightarrow$ `GOODS`
- Locations and facilities $\rightarrow$ `ADDRESS`
- Nations and jurisdictions $\rightarrow$ `COUNTRY`
- Numeric values and balances $\rightarrow$ `AMOUNT`
- Document, payment, and tax identifiers $\rightarrow$ `ID`

### Sub-Type Preservation
While the top-level entity is simplified (e.g. `ID`), the system always preserves the granular `sub_type` attribute (e.g., `COMMERCIAL_INVOICE`, `PAN_INDIA`, `SWIFT_BIC`, `IMO_NUMBER`, `UETR`). This allows core banking and screening systems to immediately route data to the appropriate compliance check without extra parsing.
