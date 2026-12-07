"""
Usage:
    Run from the repository root directory:
    $ python scripts/run_batch_predictions_detailed.py
"""

import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd

from predict import FinbertPredictor


def format_entities(entities, entity_key="entity", value_key="value"):
    """
    Formats a list of entity dictionaries into a clean, comma-separated string.
    Example: 'PERSON - JOHN DOE, AMOUNT - 5000'
    """
    if not entities:
        return ""
    items = []
    for ent in entities:
        ent_type = ent.get(entity_key, "")
        val = ent.get(value_key, "")
        if ent_type and val:
            items.append(f"{ent_type} - {val}")
    return ", ".join(items)


def extract_raw_model_tokens(raw_ml_preds):
    """
    Extracts raw token-level predictions directly from the neural network with their
    original BILOU tags, ignoring 'O' background tokens.
    Example: 'U-AMOUNT - usd, U-AMOUNT - 5000, B-PERSON - john, L-PERSON - doe'
    """
    if not raw_ml_preds:
        return ""
    tokens = []
    for pred in raw_ml_preds:
        tag = pred.get("entity", "")
        word = pred.get("word", "")
        if tag and tag != "O" and word:
            tokens.append(f"{tag} - {word}")
    return ", ".join(tokens)


def extract_raw_model_entities(predictor, raw_ml_preds, clean_text):
    """
    Extracts and merges raw model subwords and entities directly from the
    neural network output without any regex conflict resolution, banking rules,
    address merging, or fallback logic.
    """
    if not raw_ml_preds:
        return []

    # 1. Merge subword tokens (e.g. ##fc -> HDFCINBBXXX)
    merged_subwords = predictor.merge_subwords(raw_ml_preds, clean_text)

    # 2. Filter non-entity 'O' tokens
    ml_tokens_no_o = [p for p in merged_subwords if p.get("entity") != "O"]

    # 3. Merge contiguous tokens belonging to same entity
    ml_entities = predictor.merge_entities(ml_tokens_no_o, clean_text)
    return ml_entities


def run_detailed_predictions_on_file(input_path, text_col, output_path):
    timestamp = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M:%S %Z%z")
    base, ext = os.path.splitext(output_path)
    output_path = f"{base}_{timestamp}{ext}"

    print(f"Loading {os.path.basename(input_path)}...")
    if input_path.endswith(".csv"):
        df = pd.read_csv(input_path, encoding="latin1")
    else:
        df = pd.read_excel(input_path)

    print(f"Initializing FinbertPredictor for {os.path.basename(input_path)}...")
    predictor = FinbertPredictor()

    preprocessed_texts = []
    raw_model_tokens = []
    raw_model_entities = []
    regex_predictions = []
    final_predictions = []

    total = len(df)
    print(f"Processing {total} rows with raw tokens, raw entities & regex tracking...")

    for idx, text in enumerate(df[text_col].fillna(""), 1):
        # 1. Clean / Preprocess Text
        clean_text = predictor.preprocess_text(str(text))
        preprocessed_texts.append(clean_text)

        # 2. Raw Model Predictions (Direct ONNX / BERT NER output)
        raw_ml_preds = predictor.ner([clean_text], batch_size=1)[0]

        # (a) Raw token-level predictions with BILOU tags
        raw_model_tokens.append(extract_raw_model_tokens(raw_ml_preds))

        # (b) Raw model merged entities (without banking rules / regex overrides)
        ml_entities = extract_raw_model_entities(predictor, raw_ml_preds, clean_text)
        raw_model_entities.append(format_entities(ml_entities, entity_key="entity", value_key="word"))

        # 3. Custom Regex Rule Extractions
        custom_preds = predictor.extract_custom_patterns(clean_text)
        regex_predictions.append(format_entities(custom_preds, entity_key="entity", value_key="word"))

        # 4. Final Post-processed & Conflict-resolved Predictions
        final_preds = predictor.postprocess(raw_ml_preds, clean_text, custom_preds=custom_preds)
        final_predictions.append(format_entities(final_preds, entity_key="entity", value_key="value"))

        if idx % 50 == 0 or idx == total:
            print(f"  Processed {idx}/{total} rows...")

    # Append structured columns
    df["Preprocessed_Text"] = preprocessed_texts
    df["Raw_Model_Tokens"] = raw_model_tokens
    df["Raw_Model_Entities"] = raw_model_entities
    df["Regex_Predictions"] = regex_predictions
    df["Final_Predictions"] = final_predictions

    # Save output
    dir_name = os.path.dirname(output_path)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)
    if output_path.endswith(".csv"):
        df.to_csv(output_path, index=False, encoding="utf-8")
    else:
        df.to_excel(output_path, index=False)

    print(f"Successfully saved detailed predictions to {output_path}.\n")


if __name__ == "__main__":
    # # File 1
    # file_1 = "files/free_text_name_288-new.xlsx"
    # out_1 = "data/free_text_name_288-new_detailed_predictions.xlsx"
    # run_detailed_predictions_on_file(file_1, "Text", out_1)

    # # File 2
    # file_2 = "files/final_ner_evalutated.xlsx"
    # out_2 = "data/final_ner_evalutated_detailed_predictions.xlsx"
    # run_detailed_predictions_on_file(file_2, "text", out_2)

    # # File 3
    # file_3 = "files/ISO20022_USTRD_100_Mixed_Details_Test_Data.xlsx"
    # out_3 = "data/ISO20022_USTRD_100_Mixed_Details_Test_Data_detailed_predictions.csv"
    # run_detailed_predictions_on_file(file_3, "USTRD Remittance Information", out_3)

    # # File 4
    # file_4 = "files/MT700_45A_100_Sanctions_Sensitive_Free_Text(Sanctions_Sensitive_45A).csv"
    # out_4 = "data/MT700_45A_100_Sanctions_Sensitive_Free_Text(Sanctions_Sensitive_45A)_detailed_predictions.csv"
    # run_detailed_predictions_on_file(file_4, "MT700 Field 45A Free Text", out_4)

    # # File 5
    # file_5 = "files/free_text_remmitance.csv"
    # out_5 = "data/free_text_remmitance_detailed_predictions.csv"
    # run_detailed_predictions_on_file(file_5, "remittanceInformation.unstructured", out_5)

    # # File 6
    # file_6 = "files/messy_payment_screening_dataset_600_Part_1.csv"
    # out_6 = "data/messy_payment_screening_dataset_600_Part_1_detailed_predictions.csv"
    # run_detailed_predictions_on_file(file_6, "text", out_6)

    # # File 7
    # file_7 = "files/messy_payment_screening_dataset_600_Part_2.csv"
    # out_7 = "data/messy_payment_screening_dataset_600_Part_2_detailed_predictions.csv"
    # run_detailed_predictions_on_file(file_7, "text", out_7)

    file_8 = "files/synthetic_sanctions_freetext_200.xlsx"
    out_8 = "data/synthetic_sanctions_freetext_200_detailed_predictions.xlsx"
    run_detailed_predictions_on_file(file_8, "Freetext", out_8)
