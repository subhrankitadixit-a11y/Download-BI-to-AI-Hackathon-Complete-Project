# BI to AI Hackathon: Power BI storytelling and forecasting

## Start on Windows (VS Code PowerShell)
1. Extract this ZIP, open the `BI_to_AI_Hackathon` folder in VS Code.
2. Open `.env` and enter your OpenAI API key after `OPENAI_API_KEY=`. Do not share or commit this file.
3. In VS Code Terminal run:
   ```powershell
   python -m pip install -r requirements.txt
   python -m streamlit run app.py
   ```
4. Select a dashboard on the left, optionally select filters, then click **Generate Stories**.

## Project folders
- `data/`: all 8 original CSV files, filenames preserved.
- `data_extraction/`: all 6 original Python extraction/verification scripts, unchanged.
- `report_exports/`: all 5 original JSON exports, including `sales_report_full.json` (the primary app input).
- Root Python modules: Streamlit, data joins, insight calculations, OpenAI storytelling, forecasting.

## How it works
1. Reads actual page/visual definitions from `report_exports/sales_report_full.json`.
2. Joins exported fact and dimension records by semantic model keys.
3. Computes page-relevant KPI and breakdown evidence from sales records.
4. Generates a **dashboard story first** with OpenAI, or a deterministic fallback if no key/API connection.
5. Computes **monthly revenue forecasts second** with ridge regression, trend and annual seasonality, with a simple chronological holdout MAE.
6. Optionally asks OpenAI to explain the computed forecasts; supports grounded Q&A.

## Important accuracy and security notes
- This is an offline reconstructed analysis, **not a live Power BI connection**. The JSON contains report visual definitions and exported tables, not the rendered Power BI visual values or live slicer state. The sidebar filters affect only this Streamlit analysis.
- Numeric values are calculated in Python, not invented by OpenAI. Some Power BI measures count fact rows rather than distinct sales orders; the UI labels these accurately.
- Revenue and profit units follow the source data; no currency symbol is assumed.
- Forecasts are demonstration estimates, not validated production forecasts. The displayed heuristic bounds are not calibrated confidence intervals.
- OpenAI receives aggregated KPI/breakdown evidence and visual metadata, **not raw customer rows**. Confirm organizational data-sharing approval before using an external API.
- `data_extraction/extract_dashboards.py` and `extract_semantic_model.py` contain original machine-specific paths; edit these if you want to rerun extraction on another PC.
- Original `convert_all_csv_to_json.py` expects a `csv_data` folder, while this package stores originals in `data/` as requested. For re-extraction, change `CSV_DIR` to `BASE_DIR.parent / "data"` and adjust output paths, or copy the CSV files to the expected folder.
