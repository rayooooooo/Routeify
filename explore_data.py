import pandas as pd
import os

# --- IMPORTANT: EDIT THIS LIST ---
# Add the paths to your three dataset files here.
# Make sure they are placed in the 'data/' folder.
file_paths = [
    "data/kolkata_traffic_large_dummy.csv", # This can be the >100MB file
]
# --------------------------------

for file_path in file_paths:
    print("=" * 50)
    if not os.path.exists(file_path):
        print(f"ERROR: File not found at '{file_path}'")
        print("Please make sure the file exists and the path is correct.")
        continue

    try:
        # Load the dataset (add more conditions if you have other file types)
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path, on_bad_lines='skip', low_memory=False)
        elif file_path.endswith('.xlsx'):
            df = pd.read_excel(file_path)
        else:
            print(f"Unsupported file type for: {file_path}")
            continue

        print(f"File Name: {file_path}")
        print("\n--- Column Names ---")
        print(df.columns.tolist())
        print("\n--- First 5 Rows ---")
        print(df.head())
        print("\n" * 2)

    except Exception as e:
        print(f"Could not process file {file_path}. Error: {e}")