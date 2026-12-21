from llm_client import ask_openai

STORY_PROMPT = '''You are a careful business intelligence analyst. Write a structured dashboard story FIRST, not a prediction. Explain the selected Power BI page and each provided visual using its actual visual type and fields. Cite numerical evidence only from kpis/breakdowns/monthly. Include executive summary, visual-by-visual observations, trends, anomalies if supported, implications, and cautious recommendations. Do not invent values, causal explanations, filters, or missing visuals. The report JSON defines visuals, while exported fact records are used to reconstruct metrics; say this is an offline approximation, not a live visual export. Do not confuse sales line count with distinct orders. Avoid personally identifying customer data.'''
PRED_PROMPT = '''You explain a previously computed forecast. Do not change or invent forecast numbers. Give next-period outlook, risks, suggested actions, and limitations. Forecast bounds are heuristic, not calibrated confidence intervals. Forecasts are based on historical exported data, not current business conditions.'''

def generate_story(ctx,visuals):
    return ask_openai(STORY_PROMPT,{'page':ctx['page'],'visual_definitions':visuals,'computed_evidence':ctx})

def explain_forecast(ctx, forecast):
    return ask_openai(PRED_PROMPT,{'page':ctx['page'],'forecast':forecast,'historical_summary':ctx['kpis']})
