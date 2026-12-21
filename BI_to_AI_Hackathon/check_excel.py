print("Python script started", flush=True)

import pandas as pd


file_path = r"C:\Users\mpritam\Downloads\AdventureWorks Sales (1).xlsx"

# Read the original Excel sales sheet
df = pd.read_excel(
    file_path,
    sheet_name="Fact_Sales_data"
)

print("Total Rows:", len(df))

print("Column Names:")
print(df.columns.tolist())

print("Total Revenue:", df["Sales Amount"].sum())

print("Total Cost:", df["Total Product Cost"].sum())

print(
    "Total Profit:",
    df["Sales Amount"].sum() - df["Total Product Cost"].sum()
)