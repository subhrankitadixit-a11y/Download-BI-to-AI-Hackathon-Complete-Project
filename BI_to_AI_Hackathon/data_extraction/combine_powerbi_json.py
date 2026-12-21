import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Input files
dashboard_file = BASE_DIR / "all_dashboards.json"
semantic_file = BASE_DIR / "semantic_model.json"

# Output file
output_file = BASE_DIR / "complete_powerbi_export.json"

# Read dashboard JSON
with open(dashboard_file, "r", encoding="utf-8") as f:
    dashboards = json.load(f)

# Read semantic model JSON
with open(semantic_file, "r", encoding="utf-8") as f:
    semantic_model = json.load(f)

# Combine data
complete_export = {
    "reportName": dashboards.get("reportName"),
    "totalPages": dashboards.get("totalPages"),
    "pages": dashboards.get("pages", []),
    "semanticModel": semantic_model
}

# Save combined JSON
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(
        complete_export,
        f,
        indent=4,
        ensure_ascii=False
    )

print("Power BI JSON export completed successfully!")
print("Total Pages:", complete_export["totalPages"])
print("Total Tables:", len(semantic_model.get("tables", {})))
print("Output:", output_file)