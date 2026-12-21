import json
from pathlib import Path

# Change this to your report definition folder
REPORT_DIR = Path(
    r"C:\Users\kashiris\Downloads\Sales Report - MUSKAN PRITAM (1).Report\definition"
)

OUTPUT_FILE = "all_dashboards.json"


def extract_dashboards():

    pages_dir = REPORT_DIR / "pages"

    if not pages_dir.exists():
        print("Pages folder not found!")
        return

    dashboards = []

    for page_folder in pages_dir.iterdir():

        if not page_folder.is_dir():
            continue

        page_file = page_folder / "page.json"

        if not page_file.exists():
            continue

        with open(page_file, encoding="utf-8") as f:
            page_data = json.load(f)

        page_name = page_data.get(
            "displayName",
            page_folder.name
        )

        visuals = []

        visuals_dir = page_folder / "visuals"

        if visuals_dir.exists():

            for visual_folder in visuals_dir.iterdir():

                visual_file = visual_folder / "visual.json"

                if visual_file.exists():

                    with open(
                        visual_file,
                        encoding="utf-8"
                    ) as f:
                        visual_data = json.load(f)

                    visuals.append(visual_data)

        dashboards.append({
            "pageName": page_name,
            "pageId": page_folder.name,
            "pageDefinition": page_data,
            "visuals": visuals
        })

    output = {
        "reportName": "Sales Report",
        "totalPages": len(dashboards),
        "pages": dashboards
    }

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            output,
            f,
            indent=4,
            ensure_ascii=False
        )

    print("Extraction completed successfully!")
    print("Total pages:", len(dashboards))
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    extract_dashboards()
