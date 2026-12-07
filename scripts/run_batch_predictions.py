"""
Usage:
    Run from the repository root directory:
    $ python scripts/run_batch_predictions.py
"""

import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd

from predict import FinbertPredictor


def run_predictions_on_file(input_path, text_col, output_path):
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

    predictions = []
    total = len(df)

    print(f"Processing {total} rows...")
    for idx, text in enumerate(df[text_col].fillna(""), 1):
        clean_text = predictor.preprocess_text(str(text))
        preds = predictor.predict_pipeline([clean_text])[0]

        entity_list = []
        for ent in preds:
            entity_list.append(f"{ent['entity']} - {ent['value']}")

        predictions.append(", ".join(entity_list))

        if idx % 50 == 0 or idx == total:
            print(f"  Processed {idx}/{total} rows...")

    df["Predictions"] = predictions
    if output_path.endswith(".csv"):
        df.to_csv(output_path, index=False, encoding="utf-8")
    else:
        df.to_excel(output_path, index=False)
    print(f"Successfully saved predictions to {output_path}.\n")


if __name__ == "__main__":
    # # File 1
    # file_1 = "files/free_text_name_288-new.xlsx"
    # out_1 = "data/free_text_name_288-new_predictions.xlsx"
    # run_predictions_on_file(file_1, "Text", out_1)

    # # File 2
    # file_2 = "files/final_ner_evalutated.xlsx"
    # out_2 = "data/final_ner_evalutated_predictions.xlsx"
    # run_predictions_on_file(file_2, "text", out_2)

    # File 3
    # file_3 = "files/ISO20022_USTRD_100_Mixed_Details_Test_Data.xlsx"
    # out_3 = "data/ISO20022_USTRD_100_Mixed_Details_Test_Data_predictions.csv"
    # run_predictions_on_file(file_3, "USTRD Remittance Information", out_3)

    # # File 4
    # file_4 = "files/MT700_45A_100_Sanctions_Sensitive_Free_Text(Sanctions_Sensitive_45A).csv"
    # out_4 = "data/MT700_45A_100_Sanctions_Sensitive_Free_Text(Sanctions_Sensitive_45A)_predictions.csv"
    # run_predictions_on_file(file_4, "MT700 Field 45A Free Text", out_4)

    # File 5
    # file_5 = "files/free_text_remmitance.csv"
    # out_5 = "data/free_text_remmitance_predictions.csv"
    # run_predictions_on_file(file_5, "remittanceInformation.unstructured", out_5)

    # # File 6
    # file_6 = "files/messy_payment_screening_dataset_600_Part_1.csv"
    # out_6 = "data/messy_payment_screening_dataset_600_Part_1_predictions.csv"
    # run_predictions_on_file(file_6, "text", out_6)

    # # File 7
    # file_7 = "files/messy_payment_screening_dataset_600_Part_2.csv"
    # out_7 = "data/messy_payment_screening_dataset_600_Part_2_predictions.csv"
    # run_predictions_on_file(file_7, "text", out_7)

    # # File 7
    # file_8 = "files/synthetic_sanctions_freetext_200.xlsx"
    # out_8 = "data/synthetic_sanctions_freetext_200_predictions.xlsx"
    # run_predictions_on_file(file_8, "Freetext", out_8)

    # File 9
    file_9 = "files/free text review.xlsx"
    out_9 = "data/free text review_predictions.xlsx"
    run_predictions_on_file(file_9, "free text", out_9)