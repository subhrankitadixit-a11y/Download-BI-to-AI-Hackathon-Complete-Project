"""Deterministic metrics and visual-specific breakdowns, never fabricated LLM numbers."""
import pandas as pd

PAGE_GROUPS = {
 'Geography': [('Country-Region','Sales Amount'),('Country-Region','Profit')],
 'Time': [('Fiscal Year','Sales Amount'),('Fiscal Quarter','Sales Amount')],
 'Performance': [('Category','Sales Amount'),('Subcategory','Sales Amount'),('Color','Sales Amount')],
 'Profit': [('Category','Profit'),('Subcategory','Profit'),('Product','Profit'),('Country-Region','Profit')],
 'Summary': [('Fiscal Year','Sales Amount'),('Channel','Sales Amount')],
 'Reseller & Channel': [('Reseller','Sales Amount'),('Business Type','Sales Amount'),('Channel','Sales Amount')]
}

def context(df, page_name):
    rev = float(df['Sales Amount'].sum()); cost = float(df['Total Product Cost'].sum())
    result = {'page':page_name, 'row_count':int(len(df)),
      'kpis': {'Total Revenue':round(rev,2),'Total Cost':round(cost,2),
               'Profit':round(rev-cost,2),'Profit %':round((rev-cost)/rev*100,2) if rev else None,
               'Total Quantity':int(df['Order Quantity'].sum()), 'Total Orders (fact rows)':int(len(df))},
      'breakdowns':{}, 'monthly':[]}
    for group, metric in PAGE_GROUPS.get(page_name, []):
        if group not in df: continue
        valid_df = df.dropna(subset=[group]).copy()

        valid_df = valid_df[
            ~valid_df[group].astype(str).str.strip().isin([
                "[Not Applicable]",
                "",
                "nan",
                "None"
            ])
        ]

        g = (
            valid_df.groupby(group, dropna=True)[metric]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )
        result['breakdowns'][f'{metric} by {group}'] = [{group:str(k),metric:round(float(v),2)} for k,v in g.items()]
    monthly = df.dropna(subset=['OrderDate']).groupby(df['OrderDate'].dt.to_period('M'))['Sales Amount'].sum().sort_index()
    result['monthly'] = [{'month':str(k),'revenue':round(float(v),2)} for k,v in monthly.items()]
    if len(monthly)>=2:
        prev,latest=float(monthly.iloc[-2]),float(monthly.iloc[-1])
        result['latest_month_change_pct'] = round((latest-prev)/prev*100,2) if prev else None
    return result


def fallback_story(ctx, visuals):
    k=ctx['kpis']; lines=[f"### Executive story: {ctx['page']}",
      f"The selected view contains {k['Total Orders (fact rows)']:,} sales line records, with revenue of {k['Total Revenue']:,.2f}, cost of {k['Total Cost']:,.2f}, and profit of {k['Profit']:,.2f} ({k['Profit %']}% margin).",
      '### What the visuals indicate']
    for label, rows in ctx['breakdowns'].items():
        if rows:
            key = next(iter(rows[0])); metric=next(iter(rows[0].keys()-{key}))
            lines.append(f"- **{label}:** {rows[0][key]} leads at {rows[0][metric]:,.2f}.")
    if ctx.get('latest_month_change_pct') is not None:
        lines.append(f"- Latest recorded month-on-month revenue change: {ctx['latest_month_change_pct']:+.2f}%.")
    lines += ['### Business implication', 'Investigate the leading and lagging segments shown above before reallocating inventory or marketing spend.',
      '### Caveat', 'These are calculations from exported records, not live Power BI visual values. No causal explanation has been established.']
    return '\n\n'.join(lines)

if __name__ == "__main__":

    from data_loader import load_report, sales_frame

    report = load_report()

    df = sales_frame(report)
    print("\n=== CHANNEL CHECK ===")

    print("Channel column exists:", "Channel" in df.columns)

    if "Channel" in df.columns:
        print(df["Channel"].value_counts(dropna=False))

        print("\nRevenue by Channel:")
        print(
            df.groupby("Channel")["Sales Amount"].sum()
        )
    print("Total Rows:", len(df))
    print("Total Revenue:", df["Sales Amount"].sum())
    print("Total Cost:", df["Total Product Cost"].sum())
    print("Total Profit:", df["Profit"].sum())

    pages = [
    "Summary",
    "Time",
    "Performance",
    "Geography",
    "Reseller & Channel",
    "Profit"
    ]

    for page in pages:

        print("\n" + "=" * 60)
        print("PAGE:", page)
        print("=" * 60)

        ctx = context(df, page)

        story = fallback_story(ctx, [])

        print(story)