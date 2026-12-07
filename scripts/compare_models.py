import argparse
import pandas as pd
import os
import sys
import gc

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from predict import FinbertPredictor


# Configuration
DATASET_FILE = "files/synthetic_sanctions_freetext_200.xlsx"
TEXT_COL = "Freetext"
OLD_MODEL = "models/old_model"
NEW_MODEL = "models/new_model"


def parse_entities(entity_str):
    if pd.isna(entity_str) or not str(entity_str).strip():
        return set()
    entities = set()
    parts = str(entity_str).split(',')
    for p in parts:
        p = p.strip()
        if p:
            entities.add(p)
    return entities

def format_entities(entities, entity_key="entity", value_key="value"):
    if not entities:
        return ""
    items = []
    for ent in entities:
        ent_type = ent.get(entity_key, "")
        val = ent.get(value_key, "")
        if ent_type and val:
            items.append(f"{ent_type} - {val}")
    return ", ".join(items)

def extract_raw_model_entities(predictor, raw_ml_preds, clean_text):
    if not raw_ml_preds:
        return []
    merged_subwords = predictor.merge_subwords(raw_ml_preds, clean_text)
    ml_tokens_no_o = [p for p in merged_subwords if p.get("entity") != "O"]
    return predictor.merge_entities(ml_tokens_no_o, clean_text)

def run_predictions(predictor, df, text_col):
    raw_entities_list = []
    final_preds_list = []
    
    total = len(df)
    for idx, text in enumerate(df[text_col].fillna(""), 1):
        clean_text = predictor.preprocess_text(str(text))
        
        # Raw ONNX / BERT prediction
        raw_ml_preds = predictor.ner([clean_text], batch_size=1)[0]
        
        # Raw Model Entities
        ml_entities = extract_raw_model_entities(predictor, raw_ml_preds, clean_text)
        raw_entities_list.append(format_entities(ml_entities, entity_key="entity", value_key="word"))
        
        # Custom Regex Rules
        custom_preds = predictor.extract_custom_patterns(clean_text)
        
        # Final Post-processed Output
        final_preds = predictor.postprocess(raw_ml_preds, clean_text, custom_preds=custom_preds)
        final_preds_list.append(format_entities(final_preds, entity_key="entity", value_key="value"))
        
    return raw_entities_list, final_preds_list

def compute_metrics(baseline_list, new_list):
    tp_total, fp_total, fn_total = 0, 0, 0
    exact_matches = 0
    total = len(baseline_list)
    
    for base_val, new_val in zip(baseline_list, new_list):
        base_set = parse_entities(base_val)
        new_set = parse_entities(new_val)
        
        tp = len(new_set.intersection(base_set))
        fp = len(new_set - base_set)
        fn = len(base_set - new_set)
        
        tp_total += tp
        fp_total += fp
        fn_total += fn
        
        if base_set == new_set:
            exact_matches += 1

    precision = tp_total / (tp_total + fp_total) if (tp_total + fp_total) > 0 else 1.0
    recall = tp_total / (tp_total + fn_total) if (tp_total + fn_total) > 0 else 1.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    accuracy = exact_matches / total if total > 0 else 1.0
    
    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "accuracy": accuracy,
        "exact_matches": exact_matches,
        "total": total
    }

def print_metrics(name, metrics):
    print(f"\n--- Metrics for {name} ---")
    print(f"Accuracy (Exact Row Match): {metrics['accuracy']*100:.2f}% ({metrics['exact_matches']}/{metrics['total']} rows)")
    print(f"Entity-Level Precision:     {metrics['precision']:.4f}")
    print(f"Entity-Level Recall:        {metrics['recall']:.4f}")
    print(f"Entity-Level F1-Score:      {metrics['f1']:.4f}")



def main():
    if not os.path.exists(DATASET_FILE):
        print(f"Error: Dataset not found: {DATASET_FILE}")
        return

    if not os.path.exists(OLD_MODEL):
        print(f"Error: Old model directory not found: {OLD_MODEL}")
        return

    if not os.path.exists(NEW_MODEL):
        print(f"Error: New model directory not found: {NEW_MODEL}")
        return

    print(f"Loading dataset from: {DATASET_FILE}")
    if DATASET_FILE.endswith('.csv'):
        df = pd.read_csv(DATASET_FILE, encoding='latin1')
    else:
        df = pd.read_excel(DATASET_FILE)

    print("\n--- Running Baseline Model ---")
    print(f"Loading old model from: {OLD_MODEL}")
    old_predictor = FinbertPredictor(MODEL_PATH=OLD_MODEL)
    base_raw, base_final = run_predictions(old_predictor, df, TEXT_COL)
    
    del old_predictor
    gc.collect()
    
    print("\n--- Running New Model ---")
    print(f"Loading new model from: {NEW_MODEL}")
    new_predictor = FinbertPredictor(MODEL_PATH=NEW_MODEL)
    new_raw, new_final = run_predictions(new_predictor, df, TEXT_COL)
    
    raw_metrics = compute_metrics(base_raw, new_raw)
    print_metrics("Raw_Model_Entities (No regex, no post-processing)", raw_metrics)
    
    final_metrics = compute_metrics(base_final, new_final)
    print_metrics("Final_Predictions (With regex and post-processing)", final_metrics)
    
    print("\n--- Identifying Regressions in Final_Predictions ---")
    diff_count = 0
    for i, (base_val, new_val) in enumerate(zip(base_final, new_final)):
        base_set = parse_entities(base_val)
        new_set = parse_entities(new_val)
        if base_set != new_set:
            diff_count += 1
            if diff_count <= 5:
                text = str(df[TEXT_COL].iloc[i])
                print(f"\n[Deviation {diff_count}]")
                print(f"Text:      {text[:100]}...")
                print(f"Baseline:  {base_set}")
                print(f"New Model: {new_set}")
                print(f"Missing:   {base_set - new_set}")
                print(f"Extra:     {new_set - base_set}")
    
    if diff_count > 0:
        print(f"\nTotal deviations found: {diff_count}")
    else:
        print("\nNo deviations found! 100% exact match.")

if __name__ == "__main__":
    main()
