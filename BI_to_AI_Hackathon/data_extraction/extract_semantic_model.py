import json
from pathlib import Path

# Update this path with your actual folder location
MODEL_DIR = Path(
    r"C:\Users\kashiris\Downloads\Sales Report - MUSKAN PRITAM (1).SemanticModel\definition"
)

OUTPUT_FILE = "semantic_model.json"


def extract_semantic_model():

    model = {
        "database": "",
        "model": "",
        "relationships": "",
        "tables": {},
        "cultures": {}
    }

    # Read main semantic model files
    for name in ["database", "model", "relationships"]:

        file_path = MODEL_DIR / f"{name}.tmdl"

        if file_path.exists():
            model[name] = file_path.read_text(
                encoding="utf-8-sig"
            )

    # Read table definitions
    tables_dir = MODEL_DIR / "tables"

    if tables_dir.exists():

        for file_path in tables_dir.glob("*.tmdl"):

            model["tables"][file_path.stem] = (
                file_path.read_text(encoding="utf-8-sig")
            )

    # Read culture definitions
    cultures_dir = MODEL_DIR / "cultures"

    if cultures_dir.exists():

        for file_path in cultures_dir.rglob("*.tmdl"):

            model["cultures"][file_path.stem] = (
                file_path.read_text(encoding="utf-8-sig")
            )

    # Save as JSON
    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            model,
            f,
            indent=4,
            ensure_ascii=False
        )

    print("Semantic model extraction completed!")
    print("Total tables:", len(model["tables"]))
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    extract_semantic_model()
