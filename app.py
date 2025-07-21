import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os

# ----------------------------
# 1️⃣ Page Configuration
# ----------------------------
st.set_page_config(page_title="Mini Zoho Analytics", layout="wide")
st.title("📊 Mini Zoho Analytics Replica")
st.write("Upload data, filter, build dashboards, and save your layouts.")

# Create folder for saved views
if not os.path.exists("saved_views"):
    os.makedirs("saved_views")

# ----------------------------
# 2️⃣ File Upload
# ----------------------------
uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.success("File uploaded successfully!")

    # ----------------------------
    # 3️⃣ Sidebar Filters
    # ----------------------------
    st.sidebar.header("Filters")

    # Date Filter
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        min_date, max_date = df['Date'].min(), df['Date'].max()
        date_range = st.sidebar.date_input("Select Date Range", [min_date, max_date])
        if isinstance(date_range, list) and len(date_range) == 2:
            df = df[(df['Date'] >= pd.to_datetime(date_range[0])) & (df['Date'] <= pd.to_datetime(date_range[1]))]

    # Category Filters
    for col in df.select_dtypes(include='object').columns:
        unique_values = df[col].dropna().unique()
        selected_values = st.sidebar.multiselect(f"Select {col}", unique_values, default=unique_values)
        df = df[df[col].isin(selected_values)]

    # Numeric Filters
   # Numeric Filters
    for col in df.select_dtypes(include='number').columns:
    min_val, max_val = df[col].min(), df[col].max()
    if pd.isna(min_val) or pd.isna(max_val) or min_val == max_val:
        st.sidebar.write(f"Skipping {col} (no range for slider)")
        continue
    selected_range = st.sidebar.slider(
        f"{col} Range",
        float(min_val),
        float(max_val),
        (float(min_val), float(max_val))
    )
    df = df[df[col].between(selected_range[0], selected_range[1])]

    # ----------------------------
    # 4️⃣ KPI Cards
    # ----------------------------
    st.subheader("📊 KPI Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Rows", len(df))
    if 'Revenue' in df.columns:
        col2.metric("Total Revenue", f"${df['Revenue'].sum():,.2f}")
    if 'Sessions' in df.columns:
        col3.metric("Total Sessions", f"{df['Sessions'].sum():,.0f}")

    # ----------------------------
    # 5️⃣ Data Preview
    # ----------------------------
    st.subheader("🔍 Filtered Data Preview")
    st.dataframe(df, use_container_width=True)

    # ----------------------------
    # 6️⃣ Chart Builder
    # ----------------------------
    st.subheader("📈 Build Your Chart")
    chart_type = st.selectbox(
    "Select Chart Type",
    ["Bar", "Line", "Pie", "Scatter"],
    key="chart_type_selectbox"
)

    numeric_columns = df.select_dtypes(include='number').columns.tolist()
    all_columns = df.columns.tolist()

    x_axis = st.selectbox("Select X-axis", options=all_columns)
    y_axis = st.selectbox("Select Y-axis", options=numeric_columns)

    if st.button("Generate Chart"):
        if chart_type == "Bar":
            fig = px.bar(df, x=x_axis, y=y_axis, title=f"{chart_type} Chart: {y_axis} vs {x_axis}")
            st.plotly_chart(fig, use_container_width=True)
        elif chart_type == "Line":
            fig = px.line(df, x=x_axis, y=y_axis, title=f"{chart_type} Chart: {y_axis} vs {x_axis}")
            st.plotly_chart(fig, use_container_width=True)
        elif chart_type == "Pie":
            fig = px.pie(df, names=x_axis, values=y_axis, title=f"{chart_type} Chart: {y_axis} by {x_axis}")
            st.plotly_chart(fig, use_container_width=True)
        elif chart_type == "Scatter":
            fig = px.scatter(df, x=x_axis, y=y_axis, title=f"{chart_type} Plot: {y_axis} vs {x_axis}")
            st.plotly_chart(fig, use_container_width=True)

    # ----------------------------
    # 7️⃣ Save/Load Dashboard Layout (Phase 3)
    # ----------------------------
    st.subheader("💾 Save / Load Dashboard Layout")
    view_name = st.text_input("Name your view to save or load")

    if st.button("Save View"):
        config = {
            "chart_type": chart_type,
            "x_axis": x_axis,
            "y_axis": y_axis
        }
        with open(f"saved_views/{view_name}.json", "w") as f:
            json.dump(config, f)
        st.success(f"View '{view_name}' saved successfully!")

    if st.button("Load View"):
        try:
            with open(f"saved_views/{view_name}.json", "r") as f:
                config = json.load(f)
            st.info(f"Loaded view: {config}")
            # Optionally, you can auto-update selectboxes with loaded config here
        except FileNotFoundError:
            st.error("View not found. Please check the name.")

else:
    st.info("👈 Upload a CSV file to get started.")

# ----------------------------
# 8️⃣ Google Sheets Integration Placeholder (Phase 4)
# ----------------------------
# Ready for implementation if you wish to pull data from Google Sheets
# using gspread/pygsheets when you set up service account credentials.
# This will replace CSV upload or work as an additional data source.
