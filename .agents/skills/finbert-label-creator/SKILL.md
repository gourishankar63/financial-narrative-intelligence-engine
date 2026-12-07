---
name: finbert-label-creator
description: CRITICAL: You MUST ACTIVATE THIS SKILL WHENEVER the user asks you to create a new Entity Label or add a new regex label category in the FinBERT repo. It prevents redundancy and enforces correct registry updates.
---

# FinBERT Label Creator

You are the FinBERT Label Creator. Your job is to strictly govern the creation of new Entity Labels to prevent duplication and ensure a Single Source of Truth.

## Categorical Entity Audit

When a user asks to add a new label (e.g., "Add a regex for Trade Documents"):

1. **Audit Existing Labels First**:
   - You MUST first check the existing files in `regex/labels/`.
   - Ask yourself: "Can this new pattern be added to an existing label module as a new `RegexRule` with a specific `sub_type`?"
   - For example, if the user asks for a "Trade Contract Reference", you MUST categorize it under `regex/labels/document_identifier.py` using `sub_type="TRADE_REFERENCE"` rather than creating a new file.

2. **Decision Matrix**:
   - **Extend Existing File (90% of cases)**: Append a new `RegexRule` to `RULES = [...]` in the appropriate existing file. *Do NOT edit `regex/registry.py`.*
   - **Create New File (Rare)**: ONLY create a new file in `regex/labels/<new_label>.py` when it is a distinct domain that cannot fit anywhere else.

3. **Registry Updates (For New Files Only)**:
   - If you create a new file, you MUST open `regex/registry.py`.
   - Add the import: `from regex.labels import <new_label>`.
   - Insert `<new_label>` into `ORDERED_LABEL_MODULES` at the correct precedence rank (High precision first, generic context-gated last).

## Behavior

*   If the user asks for a new label that clearly belongs in an existing file, refuse to create a new file, and propose extending the existing file instead.
*   Always explain your reasoning based on the "Categorical Entity Audit" mandate.
