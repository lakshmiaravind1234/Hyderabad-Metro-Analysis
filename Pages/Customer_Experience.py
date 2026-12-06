
import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Customer Experience Analysis",
    page_icon="😊",
    layout="wide"
)

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_excel("data/cleaned Data set.xlsx")
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
    df["observation_date"] = pd.to_datetime(
        df["observation_date"], errors="coerce"
    )
    return df

df = load_data()

st.title("😊 Customer Experience Analysis")
st.markdown("### Passenger Satisfaction & Service Quality Dashboard")

# Dashboard Filters
st.markdown("---")
st.subheader("Dashboard Filters")

f1, f2, f3, f4 = st.columns(4)

with f1:
    selected_station = st.multiselect(
        "Select Station",
        options=sorted(df["station_name"].dropna().unique()),
        default=None
    )

with f2:
    selected_line = st.multiselect(
        "Select Metro Line",
        options=sorted(df["line"].dropna().unique()),
        default=None
    )

with f3:
    selected_day = st.multiselect(
        "Select Day Type",
        options=sorted(df["day_type"].dropna().unique()),
        default=None
    )

with f4:
    selected_weather = st.multiselect(
        "Select Weather",
        options=sorted(df["weather"].dropna().unique()),
        default=None
    )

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

# Apply Filters
filtered_df = df.copy()

if selected_station:
    filtered_df = filtered_df[
        filtered_df["station_name"].isin(selected_station)
    ]

if selected_line:
    filtered_df = filtered_df[
        filtered_df["line"].isin(selected_line)
    ]

if selected_day:
    filtered_df = filtered_df[
        filtered_df["day_type"].isin(selected_day)
    ]

if selected_weather:
    filtered_df = filtered_df[
        filtered_df["weather"].isin(selected_weather)
    ]

if len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = selected_dates[0]
    end_date = selected_dates[0]

filtered_df = filtered_df[
    (filtered_df["observation_date"].dt.date >= start_date) &
    (filtered_df["observation_date"].dt.date <= end_date)
]

# KPI Calculations
total_complaints = pd.to_numeric(
    filtered_df["complaints"], errors="coerce"
).sum()

avg_rating = pd.to_numeric(
    filtered_df["station_rating"], errors="coerce"
).mean()

total_lost_found = pd.to_numeric(
    filtered_df["lost_&_found_cases"], errors="coerce"
).sum()

total_maintenance = filtered_df["maintenance_issues"].notna().sum()

minor_issues = (
    filtered_df["maintenance_issues"] == "Minor"
).sum()

moderate_issues = (
    filtered_df["maintenance_issues"] == "Moderate"
).sum()

# KPI Cards
col1, col2, col3, col4, col5, col6 = st.columns(6)

col1.metric("Total Complaints", f"{total_complaints:,}")
col2.metric("Average Rating", f"{avg_rating:.2f}")
col3.metric("Lost & Found", f"{total_lost_found:,}")
col4.metric("Total Maintenance", f"{total_maintenance:,}")
col5.metric("Minor Issues", f"{minor_issues:,}")
col6.metric("Moderate Issues", f"{moderate_issues:,}")
st.markdown("---")

# Complaints by Station
st.subheader("Complaints by Station")

complaints_station = (
    filtered_df.groupby("station_name", as_index=False)
    ["complaints"].sum()
    .sort_values("complaints", ascending=False)
)

fig1 = px.bar(
    complaints_station,
    x="station_name",
    y="complaints",
    title="Total Complaints by Metro Station",
    labels={
        "station_name": "Metro Station",
        "complaints": "Total Complaints"
    }
)

st.plotly_chart(fig1, use_container_width=True)

# Average Station Rating
st.subheader("Average Station Rating by Station")

rating_station = (
    filtered_df.groupby("station_name", as_index=False)
    ["station_rating"].mean()
    .sort_values("station_rating", ascending=False)
)

fig2 = px.bar(
    rating_station,
    x="station_name",
    y="station_rating",
    title="Station-wise Average Customer Rating",
    labels={
        "station_name": "Metro Station",
        "station_rating": "Average Rating"
    }
)

st.plotly_chart(fig2, use_container_width=True)

# Monthly Complaints Trend
st.subheader("Monthly Complaints Trend")

monthly_data = filtered_df.copy()

monthly_data["month"] = (
    monthly_data["observation_date"]
    .dt.to_period("M")
    .astype(str)
)

monthly_data = (
    monthly_data.groupby("month", as_index=False)
    ["complaints"].sum()
)

fig3 = px.line(
    monthly_data,
    x="month",
    y="complaints",
    markers=True,
    title="Monthly Customer Complaints Trend",
    labels={
        "month": "Month",
        "complaints": "Total Complaints"
    }
)

st.plotly_chart(fig3, use_container_width=True)

# Lost & Found Cases by Station
st.subheader("Lost & Found Cases by Station")

lost_station = (
    filtered_df.groupby("station_name", as_index=False)
    ["lost_&_found_cases"].sum()
    .sort_values("lost_&_found_cases", ascending=False)
)

fig4 = px.bar(
    lost_station,
    x="station_name",
    y="lost_&_found_cases",
    title="Lost & Found Cases by Metro Station",
    labels={
        "station_name": "Metro Station",
        "lost_&_found_cases": "Lost & Found Cases"
    }
)

st.plotly_chart(fig4, use_container_width=True)
