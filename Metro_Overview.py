
import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Hyderabad Metro Analysis",
    page_icon="🚇",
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

# Dashboard heading
st.title("🚇 Hyderabad Metro Analysis")
st.markdown("### Metro Overview Dashboard")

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

# Dashboard Page Navigation
st.sidebar.markdown("---")
st.sidebar.subheader("Dashboard Pages")

st.sidebar.page_link(
    "Metro_Overview.py",
    label="Metro Overview",
    icon="🚇"
)

st.sidebar.page_link(
    "pages/Customer_Experience.py",
    label="Customer Experience",
    icon="👥"
)

st.sidebar.page_link(
    "pages/Peak_hours_Operations.py",
    label="Peak Hours & Operations",
    icon="🚉"
)

st.sidebar.page_link(
    "pages/Revenue_analysis.py",
    label="Revenue Analysis",
    icon="💰"
)

# Apply filters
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


# KPI calculations
total_passengers = filtered_df["total_passenger_movement"].sum()
total_revenue = filtered_df["ticket_revenue_(inr)"].sum()
total_stations = filtered_df["station_name"].nunique()
total_complaints = filtered_df["complaints"].sum()
avg_waiting = filtered_df["average_waiting_time_(min)"].mean()

# KPI cards
c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Passengers", f"{total_passengers:,.0f}")
c2.metric("Total Revenue", f"₹{total_revenue:,.0f}")
c3.metric("Total Stations", f"{total_stations}")
c4.metric("Total Complaints", f"{total_complaints:,.0f}")
c5.metric("Avg Waiting Time", f"{avg_waiting:.2f} min")

st.markdown("---")


# Station-wise passenger movement
st.subheader("Passenger Movement by Station")

station_data = (
    filtered_df
    .groupby("station_name", as_index=False)
    ["total_passenger_movement"]
    .sum()
    .sort_values(
        "total_passenger_movement",
        ascending=False
    )
)

fig1 = px.bar(
    station_data,
    x="station_name",
    y="total_passenger_movement",
    title="Total Passenger Movement by Station",
    labels={
        "station_name": "Metro Station",
        "total_passenger_movement": "Passengers"
    }
)

st.plotly_chart(fig1, use_container_width=True)


# Monthly passenger movement
st.subheader("Monthly Passenger Movement")

monthly_data = filtered_df.copy()

monthly_data["month"] = (
    monthly_data["observation_date"]
    .dt.to_period("M")
    .astype(str)
)

monthly_data = (
    monthly_data
    .groupby("month", as_index=False)
    ["total_passenger_movement"]
    .sum()
)

fig2 = px.line(
    monthly_data,
    x="month",
    y="total_passenger_movement",
    markers=True,
    title="Monthly Passenger Movement Trend"
)

st.plotly_chart(fig2, use_container_width=True)


