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
        background: linear-gradient(135deg, #f4f8fb 0%, #ffffff 58%, #e8f5fc 100%);
        color: #0b2239;
    }

    .block-container {
        max-width: 1320px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3, h4, p, span, label, small {
        color: #0b2239;
    }

    h1 {
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    h2, h3 {
        font-weight: 700;
        letter-spacing: -0.015em;
    }

    [data-testid="stCaptionContainer"] {
        color: #587184 !important;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b2239 0%, #0070ad 100%);
        border-right: 1px solid rgba(18, 171, 219, 0.35);
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #ffffff !important;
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
        background: linear-gradient(135deg, #12abdb 0%, #0070ad 100%);
        box-shadow: 0 8px 22px rgba(18, 171, 219, 0.32);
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
        color: #d9eff8 !important;
        font-size: 0.72rem;
        margin-top: 2px;
    }

    .sidebar-status {
        margin: 14px 0;
        padding: 14px;
        border-radius: 12px;
        background: rgba(232, 245, 252, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.24);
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
        background: #ffffff !important;
        border: 1px solid #dbeaf2;
        border-radius: 14px;
        box-shadow: 0 8px 24px rgba(11, 34, 57, 0.07);
    }

    [data-testid="stMetric"] {
        padding: 18px 20px;
        border-top: 4px solid #12abdb;
        box-shadow: 0 10px 28px rgba(11, 34, 57, 0.09);
    }

    [data-testid="stMetricLabel"] {
        color: #587184 !important;
        font-size: 0.82rem;
    }

    [data-testid="stMetricValue"] {
        color: #0070ad !important;
        font-weight: 700;
    }

    [data-testid="stExpander"] {
        margin-bottom: 8px;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary svg {
        color: #0b2239 !important;
    }

    .stButton > button,
    .stDownloadButton > button {
        min-height: 42px;
        border: 0;
        border-radius: 10px;
        background: linear-gradient(135deg, #0070ad 0%, #12abdb 100%);
        color: #ffffff !important;
        font-weight: 700;
        box-shadow: 0 8px 20px rgba(0, 112, 173, 0.22);
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        border: 0;
        background: linear-gradient(135deg, #0b2239 0%, #0070ad 100%);
        color: #ffffff !important;
    }

    [data-baseweb="select"] > div,
    [data-baseweb="input"] > div,
    [data-baseweb="base-input"] {
        background-color: #ffffff !important;
        border-color: #bcdbe8 !important;
        border-radius: 10px;
        color: #0b2239 !important;
        box-shadow: 0 3px 10px rgba(11, 34, 57, 0.05);
    }

    [data-baseweb="tag"] {
        background: #e8f5fc !important;
        color: #0070ad !important;
    }

    [data-testid="stTextInput"] input {
        color: #0b2239 !important;
        caret-color: #0070ad;
    }

    [data-testid="stCheckbox"] label span,
    [role="slider"] {
        color: #0b2239 !important;
    }

    [data-testid="stSlider"] [data-baseweb="slider"] div {
        background-color: #cfe7f2;
    }

    [data-testid="stSlider"] [role="slider"] {
        background: #12abdb;
        border: 3px solid #e8f5fc;
    }

    [data-testid="stTable"] table,
    [data-testid="stDataFrame"] table {
        color: #0b2239;
    }

    [data-testid="stTable"] th,
    [data-testid="stDataFrame"] th {
        background: #e8f5fc !important;
        color: #0b2239 !important;
    }

    [data-testid="stTable"] td,
    [data-testid="stDataFrame"] td {
        background: #ffffff !important;
        color: #0b2239 !important;
    }

    hr {
        border-color: #dbeaf2;
    }

    .stInfo, .stWarning, .stError {
        border-radius: 12px;
    }

    [data-testid="stVegaLiteChart"] {
        background: #ffffff;
        border: 1px solid #dbeaf2;
        border-radius: 14px;
        padding: 14px;
        box-shadow: 0 8px 24px rgba(11, 34, 57, 0.07);
    }

    [data-testid="stVegaLiteChart"] canvas,
    [data-testid="stVegaLiteChart"] svg {
        background: transparent;
    }

    [data-testid="stPopover"] > button {
        min-height: 42px;
        border: 0;
        border-radius: 10px;
        background: linear-gradient(135deg, #0070ad 0%, #12abdb 100%);
        color: #ffffff !important;
        font-weight: 700;
        box-shadow: 0 8px 20px rgba(0, 112, 173, 0.22);
    }

    [data-testid="stPopoverBody"] {
        max-width: 380px;
        border: 1px solid #bcdbe8;
        border-radius: 16px;
        background: #ffffff;
        box-shadow: 0 18px 50px rgba(11, 34, 57, 0.22);
    }

    [data-testid="stChatMessage"] {
        border: 1px solid #dbeaf2;
        border-radius: 12px;
        background: #f4f8fb;
        margin-bottom: 8px;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background: #0070ad;
        border-color: #0070ad;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) * {
        color: #ffffff !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        background: #e8f5fc;
    }

    @media (max-width: 800px) {
        .block-container {
            padding-top: 1rem;
        }

        [data-testid="stPopoverBody"] {
            width: calc(100vw - 24px);
            max-width: none;
        }

        [data-testid="stMetric"] {
            padding: 14px;
        }
    }

    /* Enterprise navy theme overrides */
    .stApp,
    [data-testid="stAppViewContainer"] {
        background: #101c2c !important;
        color: #ffffff;
    }

    h1, h2, h3, h4, p, span, label, small,
    [data-testid="stMarkdownContainer"] {
        color: #ffffff;
    }

    [data-testid="stCaptionContainer"] {
        color: #b8c9d9 !important;
    }

    [data-testid="stSidebar"] {
        background: #16283d !important;
        border-right: 1px solid rgba(18, 171, 219, 0.24);
    }

    [data-testid="stMetric"],
    [data-testid="stExpander"],
    [data-testid="stForm"],
    [data-testid="stDataFrame"],
    [data-testid="stAlert"],
    [data-testid="stVegaLiteChart"] {
        background: #1d344a !important;
        border: 1px solid rgba(184, 201, 217, 0.16);
        border-radius: 14px;
        box-shadow: 0 10px 28px rgba(3, 10, 20, 0.22);
    }

    [data-testid="stMetricLabel"] {
        color: #b8c9d9 !important;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff !important;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary svg {
        color: #ffffff !important;
    }

    [data-testid="stTable"] th,
    [data-testid="stDataFrame"] th {
        background: #16283d !important;
        color: #ffffff !important;
    }

    [data-testid="stTable"] td,
    [data-testid="stDataFrame"] td {
        background: #1d344a !important;
        color: #ffffff !important;
    }

    [data-baseweb="select"] > div,
    [data-baseweb="input"] > div,
    [data-baseweb="base-input"] {
        background-color: #1d344a !important;
        border-color: rgba(184, 201, 217, 0.28) !important;
        color: #ffffff !important;
    }

    [data-testid="stTextInput"] input {
        color: #ffffff !important;
    }

    [data-testid="stPopoverBody"] {
        background: #1d344a;
        border: 1px solid rgba(18, 171, 219, 0.55);
        color: #ffffff;
    }

    [data-testid="stPopover"] > button {
        background: linear-gradient(135deg, #0070ad 0%, #12abdb 100%);
    }

    [data-testid="stChatMessage"] {
        background: #1d344a;
        border-color: rgba(184, 201, 217, 0.18);
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background: #0070ad;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        background: #263f57;
    }

    hr {
        border-color: rgba(184, 201, 217, 0.16);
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

welcome_message="Hi! I'm your AI Data Assistant. Ask me anything about this dashboard."
if 'ask_ai_messages' not in st.session_state:
    st.session_state['ask_ai_messages']=[{'role':'assistant','content':welcome_message}]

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
header_columns=st.columns([7,1.2],gap='small')
with header_columns[1]:
    with st.popover('Ask AI',use_container_width=True):
        st.markdown('**AI Data Assistant**')
        st.caption(page_name)

        with st.container(height=400,border=True):
            for message in st.session_state['ask_ai_messages']:
                with st.chat_message(message['role']):
                    st.markdown(message['content'])

        with st.form('ask_ai_chat_form',clear_on_submit=True):
            question=st.text_input(
                'Question',
                placeholder='Ask about this dashboard...',
                label_visibility='collapsed'
            )
            submitted=st.form_submit_button('Send',use_container_width=True)

        if submitted and question.strip():
            st.session_state['ask_ai_messages'].append({'role':'user','content':question.strip()})
            st.session_state['ask_ai_pending']=question.strip()
            st.rerun()

        pending=st.session_state.pop('ask_ai_pending',None)
        if pending:
            if not use_openai:
                answer='Enable OpenAI in the sidebar to ask questions.'
            else:
                try:
                    with st.spinner('Thinking...'):
                        answer=ask_openai(
                            'Answer only from the supplied aggregated dashboard evidence and forecast. If unsupported, say so. No invented numbers or causal claims.',
                            {
                                'question':pending,
                                'conversation':st.session_state['ask_ai_messages'][:-1],
                                'page':page_name,
                                'evidence':ctx,
                                'forecast':fc
                            }
                        )
                except Exception as e:
                    answer=f'Unable to generate a response: {e}'

            st.session_state['ask_ai_messages'].append({'role':'assistant','content':answer})
            st.rerun()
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
        .mark_line(strokeWidth=3, interpolate='monotone', point=alt.OverlayMarkDef(filled=True, size=45, color='#0070ad'))
        .encode(
            x=alt.X('month:N', title=None, axis=alt.Axis(labelColor='#b8c9d9', gridColor='#365268', labelAngle=0)),
            y=alt.Y('Revenue:Q', title=None, axis=alt.Axis(labelColor='#b8c9d9', gridColor='#365268')),
            color=alt.Color(
                'Series:N',
                scale=alt.Scale(domain=['Actual revenue','Forecast revenue'], range=['#0070ad','#12abdb']),
                legend=alt.Legend(labelColor='#ffffff', titleColor='#ffffff', orient='top')
            )
        )
        .properties(height=280, background='#1d344a')
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart,use_container_width=True)
    st.dataframe(future.reset_index(),hide_index=True,use_container_width=True)
    st.caption(fc['caution'])
    if result['explanation']:st.markdown(result['explanation'])
    else:st.info('Forecasts are model-generated estimates, not OpenAI guesses. Review historical trends and validate before decisions.')
st.divider()
st.download_button('Download analysis JSON',json.dumps({'context':ctx,'forecast':fc},indent=2).encode(),'dashboard_analysis.json','application/json')
