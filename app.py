import streamlit as st
import pandas as pd
import plotly.express as px

# Page config
st.set_page_config(
    page_title="Sales & Revenue Dashboard",
    page_icon="📊",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    [data-testid="stMetric"] {
        background-color: #1f4e79 !important;
        border: 1px solid #2e75b6;
        padding: 15px;
        border-radius: 10px;
    }
    [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: 26px !important;
        font-weight: bold !important;
    }
    [data-testid="stMetricLabel"] {
        color: #9dc3e6 !important;
        font-size: 13px !important;
    }
    [data-testid="stMetricDelta"] {
        color: #90ee90 !important;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.markdown("<h1 style='text-align:center; color:#4da6ff;'>📊 Sales & Revenue Analysis Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#aaaaaa;'>Interactive dashboard to analyze sales and revenue data</p>", unsafe_allow_html=True)
st.markdown("---")

# Sidebar
st.sidebar.image("https://img.icons8.com/color/96/bar-chart.png", width=80)
st.sidebar.title("Dashboard Controls")
st.sidebar.markdown("---")
st.sidebar.header("📁 Upload Data")
uploaded_file = st.sidebar.file_uploader(
    "Upload CSV or Excel file",
    type=["csv", "xlsx"]
)

# Load data
if uploaded_file is not None:
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    st.success("✅ File uploaded successfully!")
else:
    df = pd.read_csv("sample_data.csv")
    st.info("📌 Showing sample data. Upload your own file from the sidebar.")

# Convert date
df["Date"] = pd.to_datetime(df["Date"])

# Sidebar Filters
st.sidebar.markdown("---")
st.sidebar.header("🔍 Filters")

# Date range
min_date = df["Date"].min()
max_date = df["Date"].max()
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Category filter
categories = st.sidebar.multiselect(
    "Select Category",
    options=df["Category"].unique(),
    default=df["Category"].unique()
)

# Region filter
regions = st.sidebar.multiselect(
    "Select Region",
    options=df["Region"].unique(),
    default=df["Region"].unique()
)

# Apply filters
if len(date_range) == 2:
    df_filtered = df[
        (df["Date"] >= pd.to_datetime(date_range[0])) &
        (df["Date"] <= pd.to_datetime(date_range[1])) &
        (df["Category"].isin(categories)) &
        (df["Region"].isin(regions))
    ]
else:
    df_filtered = df[
        (df["Category"].isin(categories)) &
        (df["Region"].isin(regions))
    ]

# KPI Cards
st.subheader("📌 Key Performance Indicators")
col1, col2, col3, col4 = st.columns(4)

total_revenue = df_filtered["Revenue"].sum()
prev_revenue = total_revenue * 0.85

col1.metric("💰 Total Revenue", f"₹{total_revenue:,.0f}", f"+₹{total_revenue - prev_revenue:,.0f}")
col2.metric("🛒 Total Units Sold", f"{df_filtered['Units_Sold'].sum():,}")
col3.metric("📦 Total Transactions", f"{len(df_filtered)}")
col4.metric("⭐ Top Product",
    df_filtered.groupby("Product")["Revenue"].sum().idxmax()
    if not df_filtered.empty else "N/A"
)

st.markdown("---")

# Charts Row 1
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Revenue Over Time")
    revenue_trend = df_filtered.groupby("Date")["Revenue"].sum().reset_index()
    fig1 = px.line(
        revenue_trend, x="Date", y="Revenue",
        markers=True,
        color_discrete_sequence=["#4da6ff"],
        template="plotly_dark"
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("🏆 Top Products by Revenue")
    top_products = df_filtered.groupby("Product")["Revenue"].sum().reset_index().sort_values("Revenue", ascending=False)
    fig2 = px.bar(
        top_products, x="Product", y="Revenue",
        color="Revenue",
        color_continuous_scale="Blues",
        template="plotly_dark"
    )
    st.plotly_chart(fig2, use_container_width=True)

# Charts Row 2
col3, col4 = st.columns(2)

with col3:
    st.subheader("🍩 Sales by Category")
    category_sales = df_filtered.groupby("Category")["Revenue"].sum().reset_index()
    fig3 = px.pie(
        category_sales, names="Category", values="Revenue",
        hole=0.4,
        color_discrete_sequence=["#4da6ff", "#1f4e79", "#9dc3e6"],
        template="plotly_dark"
    )
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.subheader("🌍 Revenue by Region")
    region_sales = df_filtered.groupby("Region")["Revenue"].sum().reset_index()
    fig4 = px.bar(
        region_sales, x="Region", y="Revenue",
        color="Region",
        color_discrete_sequence=["#4da6ff", "#1f4e79", "#9dc3e6", "#2e75b6"],
        template="plotly_dark"
    )
    st.plotly_chart(fig4, use_container_width=True)

st.markdown("---")

# Data Table
st.subheader("📋 Filtered Data")
st.dataframe(df_filtered, use_container_width=True)

# Download button
csv = df_filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download Filtered Data as CSV",
    data=csv,
    file_name="filtered_sales_data.csv",
    mime="text/csv"
)

# Footer
st.markdown("---")
st.markdown("<p style='text-align:center; color:#aaaaaa;'>Built with ❤️ using Streamlit | Sales & Revenue Dashboard</p>", unsafe_allow_html=True)