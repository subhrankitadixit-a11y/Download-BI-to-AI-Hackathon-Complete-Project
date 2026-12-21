import json
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

CSV_DIR = BASE_DIR / "csv_data"

OUTPUT_FILE = BASE_DIR / "table_data.json"

table_data = {}

# Check CSV folder
if not CSV_DIR.exists():
    raise FileNotFoundError(f"CSV folder not found: {CSV_DIR}")

csv_files = sorted(CSV_DIR.glob("*.csv"))

if not csv_files:
    raise FileNotFoundError("No CSV files found in csv_data folder")

for csv_file in csv_files:

    table_name = csv_file.stem

    print(f"\nProcessing: {table_name}")

    # Try common CSV encodings
    encodings = [
        "utf-8-sig",
        "utf-16",
        "cp1252",
        "cp437",
        "latin1"
    ]

    df = None
    used_encoding = None

    for encoding in encodings:

        try:
            df = pd.read_csv(
                csv_file,
                encoding=encoding,
                dtype=str,
                keep_default_na=False
            )

            used_encoding = encoding
            print(f"Successfully read using: {encoding}")
            break

        except (UnicodeDecodeError, UnicodeError):
            print(f"Failed encoding: {encoding}")

        except pd.errors.ParserError:
            print(f"Parsing failed with: {encoding}")

    if df is None:
        print(f"Unable to read: {csv_file.name}")
        continue

    # Clean column names
    df.columns = [
        col.split("[", 1)[-1].rstrip("]")
        if "[" in col and col.endswith("]")
        else col
        for col in df.columns
    ]

    # Convert dataframe to JSON
    table_data[table_name] = {
        "columns": df.columns.tolist(),
        "rows": df.to_dict(orient="records"),
        "rowCount": len(df),
        "encoding": used_encoding
    }

    print(f"Columns: {len(df.columns)}")
    print(f"Rows extracted: {len(df)}")

# Save combined JSON
with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        table_data,
        f,
        indent=4,
        ensure_ascii=False
    )

print("\n=================================")
print("CSV TO JSON CONVERSION COMPLETED")
print("=================================")

print("Total tables:", len(table_data))
print("Output:", OUTPUT_FILE)