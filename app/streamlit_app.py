import sys
from pathlib import Path

# Find the main project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add project directory to Python import path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


import streamlit as st
import pandas as pd
import plotly.express as px

from sqlalchemy import text
from src.database import get_database_engine


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Banking Analytics Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 2. CUSTOM PAGE STYLING
# ==================================================

st.markdown("""
<style>

.main-title {
    font-size: 32px;
    font-weight: bold;
    color: #17365D;
}

.subtitle {
    color: #777777;
    font-size: 15px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. DATABASE DATA LOADING
# ==================================================

@st.cache_data(ttl=30)
def load_transactions():

    engine = get_database_engine()

    query = text("""
        SELECT
            transaction_id,
            customer_id,
            transaction_date,
            transaction_type,
            amount,
            account_type,
            channel,
            balance,
            status
        FROM transactions
        ORDER BY transaction_date DESC
    """)

    with engine.connect() as connection:

        df = pd.read_sql_query(
            query,
            connection
        )

    if not df.empty:

        df["transaction_date"] = pd.to_datetime(
            df["transaction_date"]
        )

        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        )

        df["balance"] = pd.to_numeric(
            df["balance"],
            errors="coerce"
        )

    return df


# ==================================================
# 4. DASHBOARD HEADER
# ==================================================

st.markdown(
    '<div class="main-title">'
    '🏦 Banking Transaction Analytics Dashboard'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Banking Transaction Processing Engine | '
    'Real-time database-backed analytics'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==================================================
# 5. LOAD DATABASE
# ==================================================

try:

    df = load_transactions()

except Exception as error:

    st.error(
        "Unable to connect to the database. "
        "Check your MySQL service and .env configuration."
    )

    st.exception(error)

    st.stop()


if df.empty:

    st.warning(
        "No transactions found in the database. "
        "Load your CSV records before using the dashboard."
    )

    st.stop()


# ==================================================
# 6. SIDEBAR FILTERS
# ==================================================

st.sidebar.title("🔎 Dashboard Filters")

minimum_date = df["transaction_date"].min().date()
maximum_date = df["transaction_date"].max().date()

date_range = st.sidebar.date_input(
    "Select transaction date range",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date
)

selected_status = st.sidebar.multiselect(
    "Transaction Status",
    options=sorted(df["status"].dropna().unique()),
    default=sorted(df["status"].dropna().unique())
)

selected_channel = st.sidebar.multiselect(
    "Transaction Channel",
    options=sorted(df["channel"].dropna().unique()),
    default=sorted(df["channel"].dropna().unique())
)

selected_type = st.sidebar.multiselect(
    "Transaction Type",
    options=sorted(
        df["transaction_type"].dropna().unique()
    ),
    default=sorted(
        df["transaction_type"].dropna().unique()
    )
)

customer_options = sorted(
    df["customer_id"].dropna().unique()
)

selected_customer = st.sidebar.multiselect(
    "Customer ID",
    options=customer_options,
    default=customer_options
)


# ==================================================
# 7. APPLY FILTERS
# ==================================================

if isinstance(date_range, tuple) and len(date_range) == 2:

    start_date, end_date = date_range

else:

    st.warning("Please select both a start date and end date.")

    st.stop()


filtered_df = df[
    (df["transaction_date"].dt.date >= start_date)
    &
    (df["transaction_date"].dt.date <= end_date)
    &
    (df["status"].isin(selected_status))
    &
    (df["channel"].isin(selected_channel))
    &
    (df["transaction_type"].isin(selected_type))
    &
    (df["customer_id"].isin(selected_customer))
].copy()


st.sidebar.divider()

if st.sidebar.button("🔄 Refresh Database Data"):

    st.cache_data.clear()

    st.rerun()


# ==================================================
# 8. FILTERED DATA CHECK
# ==================================================

st.subheader("📊 Executive Summary")

if filtered_df.empty:

    st.info("No transactions match your selected filters.")

    st.stop()


# ==================================================
# 9. KPI CALCULATIONS
# ==================================================

total_transactions = len(filtered_df)

successful_df = filtered_df[
    filtered_df["status"] == "SUCCESS"
]

failed_df = filtered_df[
    filtered_df["status"] == "FAILED"
]

pending_df = filtered_df[
    filtered_df["status"] == "PENDING"
]

total_value = filtered_df["amount"].sum()

successful_value = successful_df["amount"].sum()


# ==================================================
# 10. KPI CARDS
# ==================================================

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Transactions",
    f"{total_transactions:,}"
)

col2.metric(
    "Successful",
    f"{len(successful_df):,}"
)

col3.metric(
    "Failed",
    f"{len(failed_df):,}"
)

col4.metric(
    "Pending",
    f"{len(pending_df):,}"
)


col5, col6, col7, col8 = st.columns(4)

col5.metric(
    "Total Transaction Value",
    f"₹{total_value:,.2f}"
)

col6.metric(
    "Successful Value",
    f"₹{successful_value:,.2f}"
)

col7.metric(
    "Successful Credit",
    f"₹{successful_df.loc[successful_df['transaction_type'] == 'CREDIT', 'amount'].sum():,.2f}"
)

col8.metric(
    "Successful Debit",
    f"₹{successful_df.loc[successful_df['transaction_type'] == 'DEBIT', 'amount'].sum():,.2f}"
)


st.divider()


# ==================================================
# 11. DAILY TRANSACTION TREND
# ==================================================

st.subheader("📈 Daily Transaction Trend")

daily_summary = (
    filtered_df
    .groupby(
        filtered_df["transaction_date"].dt.date
    )
    .agg(
        transaction_count=("transaction_id", "count"),
        transaction_value=("amount", "sum")
    )
    .reset_index()
)

daily_summary.rename(
    columns={"transaction_date": "Date"},
    inplace=True
)

fig_daily = px.line(
    daily_summary,
    x="Date",
    y="transaction_value",
    markers=True,
    title="Daily Transaction Value",
    labels={
        "transaction_value": "Transaction Value (₹)",
        "Date": "Transaction Date"
    }
)

st.plotly_chart(
    fig_daily,
    use_container_width=True
)


# ==================================================
# 12. TRANSACTION TYPE ANALYSIS
# ==================================================

left, right = st.columns(2)

with left:

    st.subheader("Transaction Type Analysis")

    type_summary = (
        filtered_df
        .groupby("transaction_type")["amount"]
        .sum()
        .reset_index()
    )

    fig_type = px.bar(
        type_summary,
        x="transaction_type",
        y="amount",
        color="transaction_type",
        title="Credit vs Debit vs Transfer",
        labels={
            "transaction_type": "Transaction Type",
            "amount": "Amount (₹)"
        }
    )

    st.plotly_chart(
        fig_type,
        use_container_width=True
    )


# ==================================================
# 13. CHANNEL ANALYSIS
# ==================================================

with right:

    st.subheader("Channel Analysis")

    channel_summary = (
        filtered_df
        .groupby("channel")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
    )

    fig_channel = px.pie(
        channel_summary,
        names="channel",
        values="amount",
        hole=0.45,
        title="Transaction Value by Channel"
    )

    st.plotly_chart(
        fig_channel,
        use_container_width=True
    )


# ==================================================
# 14. TRANSACTION STATUS ANALYSIS
# ==================================================

left, right = st.columns(2)

with left:

    st.subheader("Transaction Status Distribution")

    status_summary = (
        filtered_df["status"]
        .value_counts()
        .rename_axis("status")
        .reset_index(name="count")
    )

    fig_status = px.pie(
        status_summary,
        names="status",
        values="count",
        hole=0.5,
        title="Successful vs Failed vs Pending"
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True
    )


# ==================================================
# 15. CUSTOMER RANKING
# ==================================================

with right:

    st.subheader("Top Customers")

    customer_summary = (
        successful_df
        .groupby("customer_id")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
        .head(5)
    )

    fig_customer = px.bar(
        customer_summary,
        x="amount",
        y="customer_id",
        orientation="h",
        title="Top 5 Customers by Successful Value",
        labels={
            "amount": "Successful Transaction Value (₹)",
            "customer_id": "Customer ID"
        }
    )

    fig_customer.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        fig_customer,
        use_container_width=True
    )


st.divider()


# ==================================================
# 16. TRANSACTION DATA TABLE
# ==================================================

st.subheader("📋 Transaction Details")

search_id = st.text_input(
    "Search by Transaction ID or Customer ID"
)

display_df = filtered_df.copy()

if search_id:

    search_value = search_id.strip().upper()

    display_df = display_df[
        display_df["transaction_id"].str.upper().str.contains(
            search_value,
            na=False
        )
        |
        display_df["customer_id"].str.upper().str.contains(
            search_value,
            na=False
        )
    ]


st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)


# ==================================================
# 17. FAILED AND PENDING TRANSACTIONS
# ==================================================

st.subheader("⚠️ Failed and Pending Transactions")

attention_df = filtered_df[
    filtered_df["status"].isin(["FAILED", "PENDING"])
]

st.dataframe(
    attention_df,
    use_container_width=True,
    hide_index=True
)


# ==================================================
# 18. DOWNLOAD FILTERED REPORT
# ==================================================

csv_data = display_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Transactions CSV",
    data=csv_data,
    file_name="banking_filtered_transactions.csv",
    mime="text/csv"
)


# ==================================================
# 19. FOOTER
# ==================================================

st.divider()

st.caption(
    "Banking Transaction Processing Engine | "
    "Python | Streamlit | MySQL | Pandas | Plotly"
)
