import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Read existing Power BI JSON
with open(
    BASE_DIR / "complete_powerbi_export.json",
    "r",
    encoding="utf-8"
) as f:
    report_data = json.load(f)

# Read actual table records
with open(
    BASE_DIR / "table_data.json",
    "r",
    encoding="utf-8"
) as f:
    table_data = json.load(f)

# Add table records
report_data["tableData"] = table_data

# Save final JSON
output_file = BASE_DIR / "sales_report_full.json"

with open(
    output_file,
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        report_data,
        f,
        indent=4,
        ensure_ascii=False
    )

print("Final Power BI JSON created successfully!")
print("Total Pages:", report_data.get("totalPages"))
print("Total Tables:", len(table_data))
print("Output:", output_file)