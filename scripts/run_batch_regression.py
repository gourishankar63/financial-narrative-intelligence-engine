"""
Batch Regression Test Suite & Verification Script
Usage:
    python scripts/run_batch_regression.py
"""

import os
import sys
import time

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from predict import FinbertPredictor


def run_regression_on_dataset(predictor, file_path, text_col):
    print("=" * 80)
    print(f"REGRESSION TEST: {os.path.basename(file_path)}")
    print("=" * 80)

    if not os.path.exists(file_path):
        print(f"File not found: {file_path}. Skipping.")
        return

    if file_path.endswith(".csv"):
        df = pd.read_csv(file_path, encoding="latin1")
    else:
        df = pd.read_excel(file_path)

    total_rows = len(df)
    texts = df[text_col].fillna("").astype(str).tolist()

    start_time = time.time()
    batch_preds = predictor.predict_pipeline(texts)
    elapsed_time = time.time() - start_time

    total_entities = 0
    valid_offsets = 0
    invalid_offsets = 0
    entity_counts = {}

    for idx, (raw_text, preds) in enumerate(zip(texts, batch_preds)):
        for ent in preds:
            total_entities += 1
            entity_type = ent["entity"]
            entity_counts[entity_type] = entity_counts.get(entity_type, 0) + 1

            start = ent.get("start")
            end = ent.get("end")

            if start is not None and end is not None:
                if 0 <= start <= end <= len(raw_text):
                    valid_offsets += 1
                else:
                    invalid_offsets += 1
                    print(f"  [OFFSET ERROR] Row {idx}: Bounds [{start}, {end}] out of range for len {len(raw_text)}")

    print(f"Rows Processed     : {total_rows}")
    print(f"Inference Time     : {elapsed_time:.2f} seconds ({total_rows / elapsed_time:.1f} rows/sec)")
    print(f"Total Entities     : {total_entities}")
    print(
        f"Offset Validity    : {valid_offsets}/{total_entities} ({100.0 * valid_offsets / max(1, total_entities):.2f}% Pass)"
    )
    print(f"Offset Errors      : {invalid_offsets}")
    print("\nEntity Distribution:")
    for etype, count in sorted(entity_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  - {etype:<25}: {count}")
    print("\n")


def main():
    print("Initializing FinbertPredictor for Batch Regression Suite...")
    predictor = FinbertPredictor()

    datasets = [
        ("files/ISO20022_USTRD_100_Mixed_Details_Test_Data.xlsx", "USTRD Remittance Information"),
        ("files/MT700_45A_100_Sanctions_Sensitive_Free_Text(Sanctions_Sensitive_45A).csv", "MT700 Field 45A Free Text"),
        ("files/messy_payment_screening_dataset_600_Part_1.csv", "text"),
        ("files/messy_payment_screening_dataset_600_Part_2.csv", "text"),
    ]

    for file_path, text_col in datasets:
        run_regression_on_dataset(predictor, file_path, text_col)

    print("=" * 80)
    print("BATCH REGRESSION SUITE COMPLETED SUCCESSFULLY")
    print("=" * 80)


if __name__ == "__main__":
    main()
