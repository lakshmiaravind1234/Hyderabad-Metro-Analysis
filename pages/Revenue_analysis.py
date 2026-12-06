
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Revenue Analysis",
    page_icon="💰",
    layout="wide"
)

@st.cache_data
def load_data():
    df = pd.read_excel("data/cleaned Data set.xlsx")
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
    df["observation_date"] = pd.to_datetime(
        df["observation_date"], errors="coerce"
    )
    return df

df = load_data()

st.title("💰 Revenue Analysis")
st.markdown("### Hyderabad Metro Revenue Dashboard")
st.markdown("---")

# Filters
st.subheader("Revenue Filters")

f1, f2, f3 = st.columns(3)

with f1:
    stations = st.multiselect(
        "Select Station",
        sorted(df["station_name"].dropna().unique())
    )

with f2:
    lines = st.multiselect(
        "Select Metro Line",
        sorted(df["line"].dropna().unique())
    )

with f3:
    days = st.multiselect(
        "Select Day Type",
        sorted(df["day_type"].dropna().unique())
    )

# Apply filters
filtered_df = df.copy()

if stations:
    filtered_df = filtered_df[
        filtered_df["station_name"].isin(stations)
    ]

if lines:
    filtered_df = filtered_df[
        filtered_df["line"].isin(lines)
    ]

if days:
    filtered_df = filtered_df[
        filtered_df["day_type"].isin(days)
    ]
# Date Range Filter
st.sidebar.subheader("Date Range")

min_date = df["observation_date"].min().date()
max_date = df["observation_date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = selected_dates[0]
    end_date = selected_dates[0]
# KPI calculations
total_revenue = filtered_df["ticket_revenue_(inr)"].sum()

avg_revenue = filtered_df["ticket_revenue_(inr)"].mean()

station_revenue = (
    filtered_df.groupby("station_name")
    ["ticket_revenue_(inr)"].sum()
)

highest_station = (
    station_revenue.idxmax()
    if not station_revenue.empty else "N/A"
)

# KPI cards
c1, c2, c3 = st.columns(3)

c1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
c2.metric("Average Revenue per Record", f"₹{avg_revenue:,.2f}")
c3.metric("Top Revenue Station", highest_station)

st.markdown("---")

# Station-wise Revenue
st.subheader("Revenue by Station")

station_data = (
    filtered_df.groupby("station_name", as_index=False)
    ["ticket_revenue_(inr)"].sum()
    .sort_values("ticket_revenue_(inr)", ascending=False)
)

fig1 = px.bar(
    station_data,
    x="station_name",
    y="ticket_revenue_(inr)",
    title="Station-wise Ticket Revenue",
    labels={
        "station_name": "Metro Station",
        "ticket_revenue_(inr)": "Revenue (INR)"
    }
)

st.plotly_chart(fig1, use_container_width=True)

# Monthly Revenue
st.subheader("Monthly Revenue Trend")

monthly = filtered_df.copy()

monthly["month"] = (
    monthly["observation_date"]
    .dt.to_period("M")
    .astype(str)
)

monthly_data = (
    monthly.groupby("month", as_index=False)
    ["ticket_revenue_(inr)"].sum()
)

fig2 = px.line(
    monthly_data,
    x="month",
    y="ticket_revenue_(inr)",
    markers=True,
    title="Monthly Ticket Revenue"
)

st.plotly_chart(fig2, use_container_width=True)
