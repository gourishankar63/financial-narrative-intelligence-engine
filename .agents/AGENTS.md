# FinBERT Regex Engine & Entity Governance Guidelines

> [!IMPORTANT]
> **CRITICAL DIRECTIVE: ZERO FALSE-POSITIVES (100% PRECISION TARGET)**
> In banking AML, sanctions screening, and trade finance (ISO 20022 / MT700) pipelines, **eliminating false positives is the single highest priority requirement**.
>
> A false positive match can cause false compliance alerts, mis-route transaction payloads, or block legitimate banking operations. Every pattern and rule MUST be engineered for **maximum precision** (only true positives). If a pattern is ambiguous or risks capturing non-entity text, it MUST be gated with strict context keywords, checksum validation, or negative lookaheads.

---

## 1. Categorical Entity Audit & Single Source of Truth

Before creating any new label file or adding regex patterns:

1. **Audit Existing Labels First**:
   - Review the 44 existing label modules in `regex/labels/`.
   - **Check for Category Fit**: Can the new pattern/entity be added to an existing label module as a new `RegexRule` / `sub_type`?
     * *Example*: Trade contract references (`VGSM-25/005`, `CGSM-25/002`, `Q+50228388`) belong under `DOCUMENT_IDENTIFIER` (`sub_type="TRADE_REFERENCE"`) because ISO 20022 and SWIFT MT700 treat trade contract references as backing transaction documents alongside invoices and POs.
   - **Avoid Redundant Module Creation**: Do NOT create a new label file if an existing categorical file naturally owns the domain.

2. **Decision Matrix for Adding Patterns**:
   - **Extend Existing File**: If the entity shares a domain (e.g. new invoice format, transport document, bank ID variant), append a new `RegexRule` with an explicit `sub_type` in the corresponding file in `regex/labels/`.
   - **Create New File**: Create a new file in `regex/labels/<new_label>.py` ONLY when a distinct, non-overlapping entity label is required that is registered in `labels.txt` and cannot be categorized under existing files.

---

## 2. ISO 20022 & SWIFT MT700 Real-World Telemetry Standards

All regex patterns and label rules must be optimized for real-world banking telemetry:

1. **ISO 20022 Remittance Messages (`RmtInf/Ustrd`, `RefrdDocInf`)**:
   - **Slash-Tag Syntax**: Must support standard ISO 20022 slash-tagged remittance references (`/INV/`, `/PO/`, `/ROC/`, `/CTR/`, `/CN/`, `/DN/`, `/LC/`, `/BL/`, `/AWB/`).
   - **Unstructured Remittance**: Must capture unstructured free-text remittance strings without misidentifying non-document words.

2. **SWIFT MT700 Trade Finance Messages (Fields 20, 21, 45A, 46A, 47A)**:
   - **Field 45A/46A Support**: Must support commercial invoices, proforma invoices (`PI-`), purchase orders (`PO-`), transport documents (Ocean B/L `MAEU...`, Air Waybill `AWB-`), Letter of Credit numbers (`LC/HDFC/...`), and trade contract references.
   - **Separator Flexibility**: Must support hyphen `-`, slash `/`, and plus `+` separators (e.g. `VGSM-25/005`, `CGSM-25/002`, `Q+50228388`, `REF+12345`).
   - **Case Insensitivity**: Must seamlessly handle 100% UPPERCASE text (standard in SWIFT MT700 legacy streams), lowercase, and TitleCase.

---

## 3. Advanced Accuracy & Anti-Collision Guidelines (Zero False-Positives)

To maximize precision and guarantee zero false positives in production:

1. **Programmatic Checksum Validation**:
   - For structured IDs with algorithmic check digits (credit cards, IBANs, ISINs, shipping containers, IPv4/v6), attach a `validator` function from `regex/validators/` to the `RegexRule`.

2. **Prefix Delimiter Strictness**:
   - Never use optional spaces after identifier prefixes (e.g., do NOT use `INVOICE\s*` or `INV[ -]?`).
   - Require explicit delimiters (`INV-`, `INV/`) or digit transitions (`INV2026`) so common English words (e.g., `INVOICE amount`) are never captured as document IDs.

3. **Hyphen-Aware Token Boundaries**:
   - Use hyphen-aware boundaries `(?<![A-Za-z0-9-]) ... (?![A-Za-z0-9-])` for fallback and generic patterns. Standard word boundaries `\b` treat hyphens as non-word chars, causing false sub-segment matches inside longer hyphenated tokens (e.g., matching sub-tokens of UUIDs/UETRs).

4. **Explicit Anti-Collision Lookaheads**:
   - Include negative lookaheads in generic fallback patterns for overlapping formats:
     * Exclude UUIDs/UETRs: `(?![0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12})`
     * Exclude ISINs: `(?![A-Z]{2}[A-Z0-9]{9}\d\b)`
     * Exclude Currency codes: `(?!" + _CURRENCY_CODES + r"\b)`

5. **Priority Rank & Context Keyword Gating**:
   - `Priority.HIGH`: Checksum-validated rules, explicit prefix patterns, and slash-tags. Overrides ML predictions in overlapping spans.
   - `Priority.MEDIUM`: Format-specific rules requiring targeted context keywords.
   - `Priority.LOW`: Generic numeric or fallback alphanumeric rules (mandatory `context_keywords` required).

---

## 4. How to Update Registry (`regex/registry.py`)

### Case A: Adding a Rule to an Existing Label (90% of cases)
1. Open `regex/labels/<label_name>.py`.
2. Define the new pattern string and append a `RegexRule` to `RULES = [...]` with a descriptive `sub_type`.
3. **No registry edits needed** — `registry.py` automatically loads all rules from `RULES`.

### Case B: Adding a Brand New Label Module
1. Create `regex/labels/<new_label>.py` defining `RULES: List[RegexRule]`.
2. Open `regex/registry.py`:
   - Add import: `from regex.labels import <new_label>`
   - Insert `<new_label>` into `ORDERED_LABEL_MODULES` at the correct precedence rank (high-precision first, generic context-gated last).

---

## 5. How to Update Test Cases (`regex/tests/test_all_labels.py`)

1. Open `regex/tests/test_all_labels.py`.
2. Find the test class corresponding to the modified label (e.g., `TestDocumentIdentifier`).
3. **Add Positive Tests**: Add `("TEXT_STRING", "context_keyword")` tuple to `@pytest.mark.parametrize` under `test_<label>`.
4. **Add Negative Tests**: Add collision test strings to `test_<label>_negatives` ensuring no false matches on ISINs, UUIDs, Money, or Quantities.
5. **Run Full Test Suite**:
   ```bash
   pytest regex/tests/test_all_labels.py -v
   ```
   Ensure 100% of test cases pass cleanly before committing changes.
