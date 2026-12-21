import json

with open("all_dashboards.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("\nPOWER BI DASHBOARD EXTRACTION SUMMARY")
print("=" * 50)

print("Total Pages:", data["totalPages"])

for page in data["pages"]:

    page_name = page["pageName"]
    visuals = page["visuals"]

    print(f"\nPage: {page_name}")
    print(f"Total Visuals: {len(visuals)}")

    for visual in visuals:

        visual_type = visual.get("visual", {}).get(
            "visualType", "Unknown"
        )

        print("  -", visual_type)

print("\nVerification completed!")