"""
How to use:
    1. Set your INPUT_FILE path below (Excel .xlsx or CSV .csv).
    2. Set the TEXT_COLUMN name (or leave empty "" to auto-detect).
    3. Run in terminal:
           python simple_predict.py
"""

import os
import time
import pandas as pd
import requests

# =============================================================================
# 1. CONFIGURE YOUR FILE AND SETTINGS HERE
# =============================================================================

# Path to your input Excel (.xlsx) or CSV (.csv) file
INPUT_FILE = "files/synthetic_sanctions_freetext_200.xlsx"

# Name of the column in your file that contains the text
# (Leave empty "" to let the script automatically find the text column)
TEXT_COLUMN = "Freetext"

# Output file path (Leave empty "" to auto-save as "<INPUT_FILE>_output.xlsx")
OUTPUT_FILE = ""

# Deployed FinBERT API URL
API_URL = "http://localhost:8000/predict"


# =============================================================================
# 2. PREDICTION LOGIC (No need to modify below)
# =============================================================================


def run_predictions():
    print("=" * 60)
    print(" FinBERT File Prediction Process")
    print("=" * 60)

    # Check if input file exists
    if not os.path.exists(INPUT_FILE):
        print(f"\n❌ Error: File not found: {INPUT_FILE}")
        print("Please check the 'INPUT_FILE' path at the top of simple_predict.py")
        return

    # 1. Read the input file
    print(f"\n1. Reading file: {INPUT_FILE}")
    if INPUT_FILE.lower().endswith(".csv"):
        try:
            df = pd.read_csv(INPUT_FILE, encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(INPUT_FILE, encoding="latin1")
    elif INPUT_FILE.lower().endswith((".xlsx", ".xls")):
        df = pd.read_excel(INPUT_FILE)
    else:
        print("❌ Error: Unsupported file format. Please use a .xlsx, .xls, or .csv file.")
        return

    print(f"   Loaded {len(df)} rows.")

    # 2. Determine text column
    target_col = TEXT_COLUMN.strip()
    if not target_col:
        common_col_names = [
            "text",
            "Text",
            "Free_Text",
            "free_text",
            "narration",
            "Narration",
            "description",
            "message",
        ]
        for col_name in common_col_names:
            if col_name in df.columns:
                target_col = col_name
                break
        if not target_col:
            # Fallback to first text column
            for col_name in df.columns:
                if df[col_name].dtype == "object":
                    target_col = col_name
                    break
        if not target_col:
            target_col = df.columns[0]
        print(f"2. Auto-detected text column: '{target_col}'")
    else:
        if target_col not in df.columns:
            print(f"❌ Error: Column '{target_col}' not found in file. Available columns: {list(df.columns)}")
            return
        print(f"2. Using specified text column: '{target_col}'")

    # 3. Process each row
    total_rows = len(df)
    print(f"\n3. Sending {total_rows} rows to FinBERT ({API_URL})...")

    predictions = []
    start_total_time = time.time()

    for idx, row in df.iterrows():
        text_val = str(row[target_col]) if pd.notna(row[target_col]) else ""

        try:
            res = requests.post(
                API_URL,
                json={"text": text_val},
                headers={"Content-Type": "application/json"},
                timeout=30,
            )

            if res.status_code == 200:
                entities = res.json().get("entities", [])
                ent_str = ", ".join(f"{e.get('entity')} - {e.get('value')}" for e in entities)
                predictions.append(ent_str)
            else:
                predictions.append("")

        except Exception as e:
            predictions.append(f"ERROR: {str(e)}")

        # Print progress update
        current_row = idx + 1
        if current_row % 10 == 0 or current_row == total_rows:
            print(f"   Processed {current_row}/{total_rows} rows...")

    # 4. Create clean output DataFrame with ONLY Text and Predictions
    output_df = pd.DataFrame({"Text": df[target_col], "Predictions": predictions})

    # 5. Determine output file path and save
    out_path = OUTPUT_FILE.strip()
    if not out_path:
        base, ext = os.path.splitext(INPUT_FILE)
        out_path = f"{base}_output{ext}"

    if out_path.lower().endswith(".csv"):
        output_df.to_csv(out_path, index=False, encoding="utf-8")
    else:
        output_df.to_excel(out_path, index=False)

    total_time_taken = round(time.time() - start_total_time, 2)

    print("\n" + "=" * 60)
    print(" ✅ Completed Successfully!")
    print(f" Output File    : {out_path}")
    print(f" Columns Saved  : ['Text', 'Predictions']")
    print(f" Total Rows     : {total_rows}")
    print(f" Time Taken     : {total_time_taken} seconds")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run_predictions()
