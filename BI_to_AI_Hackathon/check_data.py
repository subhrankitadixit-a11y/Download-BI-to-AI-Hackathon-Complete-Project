import pandas as pd

file_path = r"C:\Users\mpritam\Downloads\AdventureWorks Sales (1).xlsx"

# Check Sales Order dimension
df = pd.read_excel(
    file_path,
    sheet_name="Sales Order_data",
    engine="openpyxl"
)

print("\n=== SALES ORDER COLUMNS ===")
print(df.columns.tolist())

print("\n=== FIRST 5 ROWS ===")
print(df.head())

print("\n=== TOTAL ROWS ===")
print(len(df))
