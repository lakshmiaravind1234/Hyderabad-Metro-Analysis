import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Page Configuration
st.set_page_config(
    page_title="Peak Hours & Operations",
    layout="wide"
)

# Load Dataset
@st.cache_data
def load_data():
    df = pd.read_excel("data/cleaned Data set.xlsx")

    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]

    df["observation_date"] = pd.to_datetime(
        df["observation_date"]
    )

    return df

df = load_data()

# Dashboard Title
st.title("Peak Hours & Operations Dashboard")
st.markdown("---")
# Dashboard Filters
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

total_passengers = filtered_df["total_passenger_movement"].sum()

avg_train_frequency = filtered_df["train_frequency_(min)"].mean()

total_train_delays = filtered_df["train_delays"].sum()

avg_waiting_time = filtered_df["average_waiting_time_(min)"].mean()


# KPI Cards

st.markdown("---")
st.subheader("Metro Operations Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Passengers", f"{total_passengers:,.0f}")
col2.metric("Avg Train Frequency", f"{avg_train_frequency:.2f} min")
col3.metric("Total Train Delays", f"{total_train_delays:,.0f}")
col4.metric("Avg Waiting Time", f"{avg_waiting_time:.2f} min")

# Passenger Movement by Hour

st.markdown("---")
st.subheader("Passenger Movement by Hour")

hourly_passengers = (
    filtered_df.groupby("hour")["total_passenger_movement"]
    .sum()
    .reset_index()
)

fig1 = px.bar(
    hourly_passengers,
    x="hour",
    y="total_passenger_movement",
    title="Total Passenger Movement by Hour",
    labels={
        "hour": "Hour of the Day",
        "total_passenger_movement": "Total Passengers"
    },
    color="total_passenger_movement",
    color_continuous_scale="Blues"
)

fig1.update_layout(
    xaxis_title="Hour",
    yaxis_title="Passenger Movement",
    template="plotly_white"
)

st.plotly_chart(fig1, use_container_width=True)

# Train Delays by Hour

st.subheader("Train Delays by Hour")

hourly_delays = (
    filtered_df.groupby("hour")["train_delays"]
    .sum()
    .reset_index()
)

fig2 = px.line(
    hourly_delays,
    x="hour",
    y="train_delays",
    markers=True,
    title="Train Delays Across Different Hours",
    labels={
        "hour": "Hour of the Day",
        "train_delays": "Total Train Delays"
    }
)

fig2.update_layout(
    xaxis_title="Hour",
    yaxis_title="Train Delays",
    template="plotly_white"
)

st.plotly_chart(fig2, use_container_width=True)

# Average Waiting Time by Hour

st.markdown("---")
st.subheader("Average Waiting Time by Hour")

hourly_waiting = (
    filtered_df.groupby("hour")["average_waiting_time_(min)"]
    .mean()
    .reset_index()
)

fig3 = px.area(
    hourly_waiting,
    x="hour",
    y="average_waiting_time_(min)",
    title="Average Passenger Waiting Time by Hour",
    labels={
        "hour": "Hour of the Day",
        "average_waiting_time_(min)": "Average Waiting Time (Minutes)"
    }
)

fig3.update_layout(
    xaxis_title="Hour",
    yaxis_title="Waiting Time (Minutes)",
    template="plotly_white"
)

st.plotly_chart(fig3, use_container_width=True)

# Passenger Movement by Day Type

st.markdown("---")
st.subheader("Passenger Movement by Day Type")

day_passengers = (
    filtered_df.groupby("day_type")["total_passenger_movement"]
    .sum()
    .reset_index()
)

fig4 = px.pie(
    day_passengers,
    names="day_type",
    values="total_passenger_movement",
    title="Passenger Distribution by Day Type",
    hole=0.4
)

fig4.update_layout(
    template="plotly_white"
)

st.plotly_chart(fig4, use_container_width=True)

# Train Frequency by Hour

st.markdown("---")
st.subheader("Average Train Frequency by Hour")

frequency_data = (
    filtered_df.groupby("hour")["train_frequency_(min)"]
    .mean()
    .reset_index()
)

fig5 = px.bar(
    frequency_data,
    x="hour",
    y="train_frequency_(min)",
    title="Average Train Frequency Across Hours",
    labels={
        "hour": "Hour of the Day",
        "train_frequency_(min)": "Average Frequency (Minutes)"
    },
    color="train_frequency_(min)",
    color_continuous_scale="Viridis"
)

fig5.update_layout(
    xaxis_title="Hour",
    yaxis_title="Frequency (Minutes)",
    template="plotly_white"
)

st.plotly_chart(fig5, use_container_width=True)

# Station-wise Train Delays

st.markdown("---")
st.subheader("Station-wise Train Delays")

station_delays = (
    filtered_df.groupby("station_name")["train_delays"]
    .sum()
    .reset_index()
    .sort_values(by="train_delays", ascending=False)
)

fig6 = px.bar(
    station_delays,
    x="station_name",
    y="train_delays",
    title="Total Train Delays by Station",
    labels={
        "station_name": "Metro Station",
        "train_delays": "Total Train Delays"
    },
    color="train_delays",
    color_continuous_scale="Oranges"
)

fig6.update_layout(
    xaxis_title="Metro Station",
    yaxis_title="Total Train Delays",
    xaxis_tickangle=-45,
    template="plotly_white"
)

st.plotly_chart(fig6, use_container_width=True)