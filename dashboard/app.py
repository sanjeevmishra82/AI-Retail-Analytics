import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import text

from database.db_connection import ai_engine
from ai_sql.sql_generator import generate_sql
from ai_sql.sql_executor import execute_sql


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Retail Analytics",
    page_icon="R",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==================================================
# 2. CUSTOM CSS
# ==================================================

st.markdown("""
<style>

/* GLOBAL */

.stApp {
    background-color: #F5F7FB;
    color: #1E293B;
    font-family: "Segoe UI", Arial, sans-serif;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.8rem;
    padding-bottom: 3rem;
}

/* Text */

p, label, li {
    color: #334155;
}

h1, h2, h3, h4 {
    color: #172B4D !important;
    font-weight: 650 !important;
}

/* Hide Streamlit elements */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background-color: #F5F7FB;
}


/* HEADER */

.page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 20px;
    margin-bottom: 22px;
    border-bottom: 1px solid #E2E8F0;
}

.page-title {
    font-size: 30px;
    font-weight: 750;
    color: #142B4A !important;
    letter-spacing: -0.7px;
    line-height: 1.25;
    margin: 0;
}

.page-subtitle {
    font-size: 14px;
    color: #64748B !important;
    margin-top: 6px;
}

.refresh-tag {
    font-size: 12px;
    font-weight: 600;
    color: #1D4ED8 !important;
    background-color: #EFF6FF;
    border: 1px solid #BFDBFE;
    padding: 7px 12px;
    border-radius: 7px;
    white-space: nowrap;
}


/* SECTION HEADINGS */

.section-title {
    font-size: 11px;
    font-weight: 750;
    color: #64748B !important;
    letter-spacing: 1.1px;
    text-transform: uppercase;
    margin: 0 0 12px 0;
}


/* CONTAINERS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
}


/* KPI CARDS */

div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 11px;
    padding: 18px 20px;
    min-height: 105px;
}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] p {
    color: #64748B !important;
    font-size: 13px;
    font-weight: 550;
}

div[data-testid="stMetricValue"] {
    color: #142B4A !important;
    font-size: 26px;
    font-weight: 750;
}


/* INPUT FIELD */

div[data-testid="stTextInput"] input {
    background-color: #FFFFFF;
    color: #172B4D !important;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    min-height: 44px;
    font-size: 14px;
}

div[data-testid="stTextInput"] input::placeholder {
    color: #94A3B8 !important;
    opacity: 1;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #2563EB;
    box-shadow: 0 0 0 1px #2563EB;
}

/* BUTTONS */

div[data-testid="stFormSubmitButton"] button {
    background-color: #1D4ED8;
    color: #FFFFFF !important;
    border: 1px solid #1D4ED8;
    border-radius: 8px;
    min-height: 44px;
    font-size: 14px;
    font-weight: 650;
    transition: 0.2s ease;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background-color: #1E40AF;
    border-color: #1E40AF;
    color: #FFFFFF !important;
}


/* CAPTIONS */

div[data-testid="stCaptionContainer"] p {
    color: #64748B !important;
    font-size: 12px;
}


/* ALERTS */

div[data-testid="stAlert"] {
    border-radius: 8px;
}


/* EXPANDER */

div[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
}

div[data-testid="stExpander"] summary {
    color: #172B4D !important;
    font-weight: 600;
}


/* DATAFRAME */

div[data-testid="stDataFrame"] {
    border: 1px solid #E2E8F0;
    border-radius: 8px;
}


/* FOOTER */

.footer-note {
    font-size: 12px;
    color: #64748B !important;
    margin-top: 24px;
    padding-top: 16px;
    border-top: 1px solid #E2E8F0;
    line-height: 1.8;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. PLOTLY CHART STYLING
# ==================================================

def style_plotly_light(fig, height=350, showlegend=True):

    fig.update_layout(
        height=height,
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Segoe UI, Arial, sans-serif",
            size=12,
            color="#334155"
        ),

        title=dict(
            font=dict(
                size=16,
                color="#172B4D"
            ),
            x=0.02,
            xanchor="left"
        ),

        margin=dict(
            l=20,
            r=20,
            t=65,
            b=25
        ),

        showlegend=showlegend,

        legend=dict(
            font=dict(
                size=12,
                color="#334155"
            )
        )
    )

    fig.update_xaxes(
        tickfont=dict(color="#475569"),
        title_font=dict(color="#475569"),
        linecolor="#E2E8F0",
        showgrid=False
    )

    fig.update_yaxes(
        tickfont=dict(color="#475569"),
        title_font=dict(color="#475569"),
        gridcolor="#EDF1F7",
        zeroline=False
    )

    return fig


# ==================================================
# 4. DATABASE FUNCTIONS
# ==================================================

@st.cache_data(ttl=60)
def get_kpi_data():

    query = """
        SELECT
            COALESCE(SUM(total_sales), 0) AS total_revenue,
            COALESCE(SUM(profit), 0) AS total_profit,
            COUNT(DISTINCT order_id) AS total_orders,
            COALESCE(AVG(profit_margin), 0) AS avg_profit_margin
        FROM retail_sales;
    """

    with ai_engine.connect() as connection:
        return pd.read_sql(text(query), connection)


@st.cache_data(ttl=60)
def get_category_data():

    query = """
        SELECT
            category,
            SUM(total_sales) AS revenue
        FROM retail_sales
        GROUP BY category
        ORDER BY revenue DESC;
    """

    with ai_engine.connect() as connection:
        return pd.read_sql(text(query), connection)


@st.cache_data(ttl=60)
def get_region_data():

    query = """
        SELECT
            region,
            SUM(profit) AS total_profit
        FROM retail_sales
        GROUP BY region
        ORDER BY total_profit DESC;
    """

    with ai_engine.connect() as connection:
        return pd.read_sql(text(query), connection)


@st.cache_data(ttl=60)
def get_product_data():

    query = """
        SELECT
            product_name,
            category,
            SUM(total_sales) AS total_sales,
            SUM(total_cost) AS total_cost,
            SUM(profit) AS total_profit,

            CASE
                WHEN SUM(total_sales) = 0 THEN 0
                ELSE
                    (SUM(profit) / SUM(total_sales)) * 100
            END AS profit_margin

        FROM retail_sales

        GROUP BY product_name, category

        ORDER BY total_profit DESC;
    """

    with ai_engine.connect() as connection:
        return pd.read_sql(text(query), connection)


# ==================================================
# 5. AI QUERY SESSION STATE
# ==================================================

if "ai_sql_query" not in st.session_state:
    st.session_state.ai_sql_query = None

if "ai_query_results" not in st.session_state:
    st.session_state.ai_query_results = None

if "ai_query_error" not in st.session_state:
    st.session_state.ai_query_error = None

if "ai_question" not in st.session_state:
    st.session_state.ai_question = ""


# ==================================================
# 6. DASHBOARD HEADER
# ==================================================

col1, col2 = st.columns([4, 1])

with col1:

    st.markdown(
        """
        <h1 style="
            color: #142B4A;
            font-size: 32px;
            font-weight: 750;
            margin-bottom: 4px;
        ">
            Retail Analytics
        </h1>
        """,
        unsafe_allow_html=True
    )

    st.caption(
        "Sales performance, profitability and AI-powered analytics"
    )

with col2:

    st.markdown(
        """
        <div style="
            text-align: right;
            padding-top: 22px;
            color: #334155;
            font-size: 13px;
            font-weight: 600;
            background: transparent;
            border: none;
        ">
            Data cache: 60 seconds
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()
# ==================================================
# 7. AI ANALYTICS ASSISTANT
# ==================================================

st.markdown(
    '<div class="section-title">AI QUERY ASSISTANT</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    st.subheader("Ask your retail data anything")

    st.caption(
        "Ask questions in normal English. "
        "AI generates, validates and executes the SQL query."
    )

    with st.form("ai_query_form", border=False):

        col1, col2 = st.columns([5.2, 1], gap="small")

        with col1:

            question = st.text_input(
                "Your question",
                value=st.session_state.ai_question,
                placeholder="Example: Show total profit by category",
                label_visibility="collapsed"
            )

        with col2:

            submitted = st.form_submit_button(
                "Generate Answer",
                type="primary",
                use_container_width=True
            )

    if submitted:

        st.session_state.ai_question = question

        st.session_state.ai_sql_query = None
        st.session_state.ai_query_results = None
        st.session_state.ai_query_error = None

        if not question.strip():

            st.session_state.ai_query_error = (
                "Please enter a question."
            )

        else:

            try:

                with st.spinner(
                    "AI is generating and validating SQL..."
                ):

                    sql_query = generate_sql(question)

                if sql_query:

                    st.session_state.ai_sql_query = sql_query

                    with st.spinner("Executing SQL query..."):

                        results = execute_sql(sql_query)

                    if results is not None:

                        st.session_state.ai_query_results = results

                    else:

                        st.session_state.ai_query_error = (
                            "SQL query execution failed."
                        )

                else:

                    st.session_state.ai_query_error = (
                        "Unable to generate a valid SQL query."
                    )

            except Exception as e:

                st.session_state.ai_query_error = str(e)

    # Display errors

    if st.session_state.ai_query_error:
        st.error(st.session_state.ai_query_error)

    # Display generated SQL

    if st.session_state.ai_sql_query:

        st.success("SQL query generated and validated successfully.")

        with st.expander("View Generated SQL"):

            st.code(
                st.session_state.ai_sql_query,
                language="sql"
            )

    # Display results

    if st.session_state.ai_query_results is not None:

        if len(st.session_state.ai_query_results) > 0:

            result_df = pd.DataFrame(
                st.session_state.ai_query_results
            )

            st.markdown("#### Query Results")

            st.dataframe(
                result_df,
                width="stretch",
                hide_index=True
            )

        else:

            st.info("No records found.")


st.write("")


# ==================================================
# 8. DASHBOARD DATA AND VISUALIZATION
# ==================================================

try:

    data = get_kpi_data()

    revenue = data["total_revenue"].iloc[0]
    profit = data["total_profit"].iloc[0]
    orders = data["total_orders"].iloc[0]
    margin = data["avg_profit_margin"].iloc[0]


    # ==================================================
    # 9. KPI CARDS
    # ==================================================

    st.markdown(
        '<div class="section-title">BUSINESS OVERVIEW</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    col1.metric(
        "Total Revenue",
        f"₹{revenue:,.0f}"
    )

    col2.metric(
        "Total Profit",
        f"₹{profit:,.0f}"
    )

    col3.metric(
        "Total Orders",
        f"{orders:,}"
    )

    col4.metric(
        "Average Profit Margin",
        f"{margin:.2f}%"
    )

    st.write("")


    # ==================================================
    # 10. ANALYTICS CHARTS
    # ==================================================

    st.markdown(
        '<div class="section-title">SALES & PROFITABILITY</div>',
        unsafe_allow_html=True
    )

    chart1, chart2 = st.columns(2, gap="medium")


    # REVENUE BY CATEGORY

    with chart1:

        with st.container(border=True):

            category_data = get_category_data()

            fig1 = px.bar(
                category_data,
                x="category",
                y="revenue",
                text_auto=",.0f",
                title="Revenue by Category",
                template="plotly_white"
            )

            fig1.update_traces(
                marker_color="#2563EB",
                textposition="outside",
                textfont=dict(
                    size=11,
                    color="#334155"
                ),
                cliponaxis=False
            )

            fig1 = style_plotly_light(
                fig1,
                height=350,
                showlegend=False
            )

            fig1.update_layout(
                xaxis_title=None,
                yaxis_title="Revenue (₹)"
            )

            fig1.update_yaxes(
                tickprefix="₹"
            )

            st.plotly_chart(
                fig1,
                width="stretch"
            )


    # PROFIT BY REGION

    with chart2:

        with st.container(border=True):

            region_data = get_region_data()

            fig2 = px.pie(
                region_data,
                names="region",
                values="total_profit",
                title="Profit by Region",
                hole=0.58,
                color_discrete_sequence=[
                    "#1E3A8A",
                    "#2563EB",
                    "#60A5FA",
                    "#94A3B8"
                ],
                template="plotly_white"
            )

            fig2.update_traces(
                textinfo="percent",
                textfont=dict(
                    size=12,
                    color="#FFFFFF"
                ),

                marker=dict(
                    line=dict(
                        color="#FFFFFF",
                        width=2
                    )
                ),

                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Profit: ₹%{value:,.0f}<br>"
                    "Share: %{percent}"
                    "<extra></extra>"
                )
            )

            fig2 = style_plotly_light(
                fig2,
                height=350,
                showlegend=True
            )

            fig2.update_layout(
                legend=dict(
                    title="Region",
                    orientation="v",
                    yanchor="middle",
                    y=0.5,
                    xanchor="left",
                    x=1.02
                )
            )

            st.plotly_chart(
                fig2,
                width="stretch"
            )


    st.write("")


    # ==================================================
    # 11. PRODUCT PERFORMANCE
    # ==================================================

    st.markdown(
        '<div class="section-title">PRODUCT PERFORMANCE</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        product_data = get_product_data()

        st.subheader("Product-wise Sales and Profitability")

        st.dataframe(
            product_data,
            width="stretch",
            hide_index=True,

            column_config={

                "product_name": st.column_config.TextColumn(
                    "Product Name"
                ),

                "category": st.column_config.TextColumn(
                    "Category"
                ),

                "total_sales": st.column_config.NumberColumn(
                    "Total Sales",
                    format="₹%.2f"
                ),

                "total_cost": st.column_config.NumberColumn(
                    "Total Cost",
                    format="₹%.2f"
                ),

                "total_profit": st.column_config.NumberColumn(
                    "Total Profit",
                    format="₹%.2f"
                ),

                "profit_margin": st.column_config.NumberColumn(
                    "Profit Margin",
                    format="%.2f%%"
                )

            }
        )


    # ==================================================
    # 12. FOOTER
    # ==================================================

    st.markdown("""
    <div class="footer-note">
        Data Source: PostgreSQL retail_sales table
        &nbsp; | &nbsp;
        Cached Data Duration: 60 seconds
        &nbsp; | &nbsp;
        AI Engine: Ollama Qwen 2.5
    </div>
    """, unsafe_allow_html=True)


except Exception as e:

    st.error("Unable to load dashboard data.")

    st.exception(e)
