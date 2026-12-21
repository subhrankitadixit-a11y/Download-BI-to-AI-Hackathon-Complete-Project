"""Load Power BI data and report visual definitions."""

import json
from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parent

REPORT = ROOT / "report_exports" / "sales_report_full.json"

EXCEL_FILE = ROOT / "AdventureWorks Sales dataset.xlsx"


# Load Power BI report JSON
def load_report():

    with REPORT.open(encoding="utf-8") as f:
        return json.load(f)


# Convert JSON table into DataFrame
def table_frame(report, name):

    table = report.get("tableData", {}).get(name, {})

    return pd.DataFrame(
        table.get("rows", []),
        columns=table.get("columns", [])
    )


# Load and combine sales data
def sales_frame(report):

    # STEP 1: Load complete Fact Sales data from Excel
    fact = pd.read_excel(
        EXCEL_FILE,
        sheet_name="Fact_Sales_data",
        engine="openpyxl"
    )

    if fact.empty:
        raise ValueError("No sales records found.")

    print("Fact Sales Rows:", len(fact))

    # STEP 2: Convert numeric columns
    for col in [
        "Sales Amount",
        "Total Product Cost",
        "Order Quantity"
    ]:
        fact[col] = pd.to_numeric(
            fact[col],
            errors="coerce"
        ).fillna(0)

    # STEP 3: Convert OrderDate
    fact["OrderDate"] = pd.to_datetime(
        fact["OrderDateKey"].astype("string"),
        format="%Y%m%d",
        errors="coerce"
    )

    # STEP 4: Define dimension joins
    joins = [

        (
            "Dim_Product_data",
            "ProductKey",
            ["Category", "Subcategory", "Product", "Color"]
        ),

        (
            "Dim_Customer_data",
            "CustomerKey",
            ["Country-Region", "Customer"]
        ),

        (
            "Dim_Reseller_data",
            "ResellerKey",
            ["Reseller", "Business Type", "Country-Region"]
        ),

        (
            "Dim_Sales Order_data",
            "SalesOrderLineKey",
            ["Channel", "Sales Order"]
        ),

        (
            "Dim_Sales Territory_data",
            "SalesTerritoryKey",
            ["Region", "Country"]
        ),

        (
            "Dim_Date_data",
            "OrderDateKey",
            []
        )
    ]

    # STEP 5: Merge dimension tables
    for name, key, fields in joins:

        print("\nProcessing dimension:", name)

        # Load complete Sales Order dimension from Excel
        if name == "Dim_Sales Order_data":

            dim = pd.read_excel(
                EXCEL_FILE,
                sheet_name="Sales Order_data",
                engine="openpyxl"
            )

        else:

            dim = table_frame(report, name)

        if dim.empty:

            print("Skipping empty dimension:", name)
            continue

        # Handle Date dimension
        if name == "Dim_Date_data":

            dim = dim.rename(
                columns={"DateKey": "OrderDateKey"}
            )

            fields = [
                "Fiscal Year",
                "Fiscal Quarter",
                "Month Name"
            ]

        # Select required columns
        use = [key] + [
            c for c in fields
            if c in dim.columns and c != key
        ]

        if key not in dim.columns:
            print("Skipping dimension, missing key:", key)
            continue

        dim = dim[use].copy()

        # Convert merge keys to matching data types
        fact[key] = pd.to_numeric(
            fact[key],
            errors="coerce"
        ).astype("Int64")

        dim[key] = pd.to_numeric(
            dim[key],
            errors="coerce"
        ).astype("Int64")

        # Remove invalid and duplicate dimension keys
        dim = dim.dropna(subset=[key])

        if dim[key].duplicated().any():
            raise ValueError(
                f"Duplicate dimension keys found in {name}"
            )

        # Handle overlapping column names
        suffix = {
            "Dim_Customer_data": "_customer",
            "Dim_Reseller_data": "_reseller"
        }.get(name, "_dim")

        # Merge dimension with Fact Sales
        fact = fact.merge(
            dim,
            on=key,
            how="left",
            suffixes=("", suffix),
            validate="many_to_one"
        )

        print("Merge completed:", name)

    # Create a unified geographical field

    if (
        "Country-Region" in fact.columns
        and "Country-Region_reseller" in fact.columns
    ):

        invalid = [
            "[Not Applicable]",
            "",
            "nan",
            "None"
        ]

        customer_country = fact["Country-Region"].replace(
            invalid, pd.NA
        )

        reseller_country = fact["Country-Region_reseller"].replace(
            invalid, pd.NA
        )

        fact["Country-Region"] = customer_country.fillna(
            reseller_country
        )

    # STEP 6: Calculate Profit
    fact["Profit"] = (
        fact["Sales Amount"]
        - fact["Total Product Cost"]
    )

    # STEP 7: Verify final data
    print("\n=== FINAL DATA CHECK ===")

    print("Total Rows:", len(fact))

    print(
        "Total Revenue:",
        fact["Sales Amount"].sum()
    )

    print(
        "Total Cost:",
        fact["Total Product Cost"].sum()
    )

    print(
        "Total Profit:",
        fact["Profit"].sum()
    )

    print(
        "Channel column exists:",
        "Channel" in fact.columns
    )

    if "Channel" in fact.columns:

        print("\nRevenue by Channel:")

        print(
            fact.groupby("Channel")[
                "Sales Amount"
            ].sum()
        )

        print(
            "Rows without Channel:",
            fact["Channel"].isna().sum()
        )

    return fact


# Extract Power BI visual definitions
def visual_catalog(page):

    result = []

    for v in page.get("visuals", []):

        visual = v.get("visual", {})

        typ = visual.get("visualType", "")

        if typ in (
            "textbox",
            "actionButton",
            "slicer"
        ):
            continue

        query = visual.get(
            "query", {}
        ).get("queryState", {})

        fields = {}

        for role, val in query.items():

            if isinstance(val, dict):

                fields[role] = [
                    p.get("nativeQueryRef")
                    or p.get("queryRef")
                    for p in val.get("projections", [])
                ]

        title = ""

        for item in visual.get(
            "visualContainerObjects", {}
        ).get("title", []):

            title = (
                item.get("properties", {})
                .get("text", {})
                .get("expr", {})
                .get("Literal", {})
                .get("Value", "")
                .strip("'")
            ) or title

        result.append({
            "type": typ,
            "title": title or typ,
            "fields": fields
        })

    return result