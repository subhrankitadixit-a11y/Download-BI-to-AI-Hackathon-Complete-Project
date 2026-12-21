"""Streamlit app: story first, then forecasts and Q&A."""
import json
import streamlit as st
import pandas as pd
import altair as alt
from data_loader import load_report, sales_frame, visual_catalog
from insight_engine import context, fallback_story
from prediction import forecast
from story_generator import generate_story, explain_forecast
from llm_client import ask_openai

st.set_page_config(page_title='BI to AI | Data Storytelling',page_icon='📊',layout='wide')
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Manrope', 'Segoe UI', sans-serif;
    }

    .stApp {
        background: radial-gradient(circle at 82% 10%, rgba(39, 80, 173, 0.15), transparent 28%),
                    linear-gradient(135deg, #11142d 0%, #171d3e 58%, #10162f 100%);
        color: #f4f7ff;
    }

    .block-container {
        max-width: 1320px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3, h4, p, span, label, small {
        color: #f4f7ff !important;
    }

    h1 {
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    h2, h3 {
        font-weight: 700;
    }

    [data-testid="stCaptionContainer"] {
        color: #9ba8ca !important;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #141934 0%, #11162f 100%);
        border-right: 1px solid rgba(99, 130, 255, 0.12);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #9ba8ca !important;
    }

    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 4px 4px 18px;
    }

    .sidebar-brand-mark {
        width: 38px;
        height: 38px;
        border-radius: 11px;
        background: linear-gradient(135deg, #ff38a8 0%, #7c4dff 55%, #20aee8 100%);
        box-shadow: 0 8px 22px rgba(95, 94, 255, 0.32);
        position: relative;
    }

    .sidebar-brand-mark::after {
        content: "";
        position: absolute;
        width: 19px;
        height: 19px;
        border: 3px solid #ffffff;
        border-left-color: transparent;
        border-radius: 6px;
        transform: rotate(-42deg);
        left: 8px;
        top: 7px;
    }

    .sidebar-brand-name {
        color: #ffffff !important;
        font-size: 1.05rem;
        font-weight: 700;
    }

    .sidebar-brand-subtitle {
        color: #7f8db8 !important;
        font-size: 0.72rem;
        margin-top: 2px;
    }

    .sidebar-status {
        margin: 14px 0;
        padding: 14px;
        border-radius: 12px;
        background: linear-gradient(135deg, rgba(43, 145, 255, 0.16), rgba(255, 56, 168, 0.10));
        border: 1px solid rgba(95, 130, 221, 0.18);
    }

    .sidebar-status-title {
        color: #ffffff !important;
        font-size: 0.78rem;
        font-weight: 700;
    }

    .sidebar-status-meta {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-top: 10px;
        color: #9ba8ca !important;
        font-size: 0.72rem;
    }

    .sidebar-status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #38d9a9;
        box-shadow: 0 0 10px rgba(56, 217, 169, 0.75);
    }

    [data-testid="stMetric"],
    [data-testid="stExpander"],
    [data-testid="stForm"],
    [data-testid="stDataFrame"],
    [data-testid="stAlert"] {
        background: rgba(23, 29, 62, 0.92) !important;
        border: 1px solid rgba(92, 125, 218, 0.16);
        border-radius: 12px;
    }

    [data-testid="stMetric"] {
        padding: 18px 20px;
        box-shadow: 0 12px 32px rgba(3, 7, 24, 0.18);
    }

    [data-testid="stMetricLabel"] {
        color: #9ba8ca !important;
        font-size: 0.82rem;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-weight: 700;
    }

    [data-testid="stExpander"] {
        margin-bottom: 8px;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary svg {
        color: #dce5ff !important;
    }

    .stButton > button,
    .stDownloadButton > button {
        min-height: 42px;
        border: 0;
        border-radius: 9px;
        background: linear-gradient(135deg, #ff38a8 0%, #7c4dff 55%, #2b91ff 100%);
        color: #ffffff !important;
        font-weight: 700;
        box-shadow: 0 8px 22px rgba(92, 74, 221, 0.28);
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        border: 0;
        background: linear-gradient(135deg, #ff55b6 0%, #8c63ff 55%, #3aa1ff 100%);
        color: #ffffff !important;
    }

    [data-baseweb="select"] > div,
    [data-baseweb="input"] > div,
    [data-baseweb="base-input"] {
        background-color: #1b2246 !important;
        border-color: rgba(122, 145, 210, 0.22) !important;
        border-radius: 9px;
        color: #f4f7ff !important;
    }

    [data-baseweb="tag"] {
        background: #293459 !important;
        color: #ffffff !important;
    }

    [data-testid="stTextInput"] input {
        color: #ffffff !important;
        caret-color: #35bdf5;
    }

    [data-testid="stCheckbox"] label span,
    [role="slider"] {
        color: #dce5ff !important;
    }

    [data-testid="stSlider"] [data-baseweb="slider"] div {
        background-color: #293459;
    }

    [data-testid="stSlider"] [role="slider"] {
        background: #28a9ff;
        border: 3px solid #a2dfff;
    }

    [data-testid="stTable"] table,
    [data-testid="stDataFrame"] table {
        color: #dce5ff;
    }

    [data-testid="stTable"] th,
    [data-testid="stDataFrame"] th {
        background: #1d2549 !important;
        color: #aab9df !important;
    }

    [data-testid="stTable"] td,
    [data-testid="stDataFrame"] td {
        background: #171d3e !important;
        color: #edf2ff !important;
    }

    hr {
        border-color: rgba(126, 147, 207, 0.12);
    }

    .stInfo, .stWarning, .stError {
        border-radius: 10px;
    }

    [data-testid="stVegaLiteChart"] {
        background: rgba(20, 25, 52, 0.72);
        border: 1px solid rgba(92, 125, 218, 0.14);
        border-radius: 12px;
        padding: 12px;
    }

    [data-testid="stVegaLiteChart"] canvas,
    [data-testid="stVegaLiteChart"] svg {
        background: transparent;
    }
    </style>
    """,
    unsafe_allow_html=True
)
st.markdown('<div id="dashboard"></div>', unsafe_allow_html=True)
st.title('📊 Automated Data Storytelling')
st.caption('Actual Power BI page definitions + exported sales records → grounded narrative → predictive outlook')
@st.cache_data(show_spinner='Loading exported report and sales data...')
def data():
    report=load_report()
    return report,sales_frame(report)
try:
    report, sales=data()
except Exception as e:
    st.error(f'Unable to load report: {e}');st.stop()

pages={p['pageName']:p for p in report.get('pages',[])}
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-brand-mark"></div>
            <div>
                <div class="sidebar-brand-name">BI to AI</div>
                <div class="sidebar-brand-subtitle">Analytics workspace</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown('<div id="settings"></div>', unsafe_allow_html=True)
    st.header('Dashboard controls')
    page_name=st.selectbox('Select Power BI dashboard',list(pages),index=list(pages).index('Summary') if 'Summary' in pages else 0)
    st.caption('Filters below apply to reconstructed sales metrics, not to the original Power BI session.')
    countries=sorted(sales['Country-Region'].dropna().unique().tolist()) if 'Country-Region' in sales else []
    country=st.selectbox('Customer country',['All']+countries)
    categories=sorted(sales['Category'].dropna().unique().tolist()) if 'Category' in sales else []
    category=st.selectbox('Product category',['All']+categories)
    years=sorted(sales['Fiscal Year'].dropna().unique().tolist()) if 'Fiscal Year' in sales else []
    year=st.selectbox('Fiscal year',['All']+years)
    use_openai=st.checkbox('Use OpenAI for storytelling',value=True)
    horizon=st.slider('Forecast months',1,6,3)
    generate=st.button('Generate Stories',type='primary',use_container_width=True)

filters={'country':country,'category':category,'year':year}
if st.session_state.get('selection')!=(page_name,tuple(filters.values()),horizon,use_openai):
    st.session_state.pop('result',None)
    st.session_state['selection']=(page_name,tuple(filters.values()),horizon,use_openai)

if generate:
    subset=sales
    if country!='All':subset=subset[subset['Country-Region']==country]
    if category!='All':subset=subset[subset['Category']==category]
    if year!='All':subset=subset[subset['Fiscal Year']==year]
    if subset.empty:
        st.warning('No records match the selected filters.')
    else:
        ctx=context(subset,page_name); visuals=visual_catalog(pages[page_name]); warning=None
        if use_openai:
            try:
                with st.spinner('Generating dashboard story with OpenAI...'):
                    story=generate_story(ctx,visuals)
            except Exception as e:
                warning=str(e);story=fallback_story(ctx,visuals)
        else:story=fallback_story(ctx,visuals)
        # Forecast only after story has been generated.
        fc=forecast(ctx['monthly'],horizon)
        explanation=None
        if fc['available'] and use_openai and not warning:
            try:
                with st.spinner('Explaining computed predictions...'):
                    explanation=explain_forecast(ctx,fc)
            except Exception as e: warning=f'Forecast explanation unavailable: {e}'
        st.session_state['result']={'ctx':ctx,'visuals':visuals,'story':story,'forecast':fc,'explanation':explanation,'warning':warning}

result=st.session_state.get('result')
if not result:
    st.info('Choose a dashboard on the left and click **Generate Stories**.')
    st.stop()
ctx=result['ctx'];k=ctx['kpis'];fc=result['forecast']
if result['warning']:st.warning(result['warning']+' Showing available deterministic output where possible.')
st.markdown('<div id="analytics"></div>', unsafe_allow_html=True)
st.subheader('1. Dashboard Storytelling')
a,b,c,d=st.columns(4)
a.metric('Revenue',f"{k['Total Revenue']:,.0f}")
b.metric('Cost',f"{k['Total Cost']:,.0f}")
c.metric('Profit',f"{k['Profit']:,.0f}")
d.metric('Profit margin',f"{k['Profit %']}%" if k['Profit %'] is not None else 'N/A')
st.markdown(result['story'])
with st.expander('Visuals identified in the selected Power BI page'):
    st.dataframe(pd.DataFrame([{'Visual':v['title'],'Type':v['type'],'Fields':str(v['fields'])} for v in result['visuals']]),hide_index=True,use_container_width=True)
for label,rows in ctx['breakdowns'].items():
    with st.expander(label):
        st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
st.divider()
st.markdown('<div id="predictions"></div>', unsafe_allow_html=True)
st.subheader('2. Predictive Insights')
if not fc['available']:
    st.warning(fc['reason'])
else:
    st.caption(f"Model: {fc['method']} | Holdout MAE: {fc['holdout_mae']:,.2f} | Historical months: {fc['history_months']}")
    history=pd.DataFrame(ctx['monthly']).rename(columns={'revenue':'Actual revenue'}).set_index('month')
    future=pd.DataFrame(fc['forecast']).rename(columns={'predicted_revenue':'Forecast revenue'}).set_index('month')
    chart_data=history.join(future[['Forecast revenue']],how='outer').reset_index().melt(
        id_vars='month',
        var_name='Series',
        value_name='Revenue'
    ).dropna()
    chart=(
        alt.Chart(chart_data)
        .mark_line(strokeWidth=3, interpolate='monotone', point=alt.OverlayMarkDef(filled=True, size=45, color='#ffffff'))
        .encode(
            x=alt.X('month:N', title=None, axis=alt.Axis(labelColor='#9ba8ca', gridColor='#252d56', labelAngle=0)),
            y=alt.Y('Revenue:Q', title=None, axis=alt.Axis(labelColor='#9ba8ca', gridColor='#252d56')),
            color=alt.Color(
                'Series:N',
                scale=alt.Scale(domain=['Actual revenue','Forecast revenue'], range=['#20aee8','#ff38a8']),
                legend=alt.Legend(labelColor='#dce5ff', titleColor='#dce5ff', orient='top')
            )
        )
        .properties(height=280, background='#171d3e')
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart,use_container_width=True)
    st.dataframe(future.reset_index(),hide_index=True,use_container_width=True)
    st.caption(fc['caution'])
    if result['explanation']:st.markdown(result['explanation'])
    else:st.info('Forecasts are model-generated estimates, not OpenAI guesses. Review historical trends and validate before decisions.')
st.divider()
st.subheader('3. Ask AI about this dashboard')
question=st.text_input('Ask about the selected dashboard, e.g. Which category leads revenue?')
if st.button('Ask AI'):
    if not question.strip():st.warning('Enter a question first.')
    elif not use_openai:st.info('Enable OpenAI in the sidebar to ask questions.')
    else:
        try:
            answer=ask_openai('Answer only from the supplied aggregated dashboard evidence and forecast. If unsupported, say so. No invented numbers or causal claims.',{'question':question,'page':page_name,'evidence':ctx,'forecast':fc})
            st.markdown(answer)
        except Exception as e:st.error(str(e))
st.download_button('Download analysis JSON',json.dumps({'context':ctx,'forecast':fc},indent=2).encode(),'dashboard_analysis.json','application/json')
