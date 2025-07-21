import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os

st.set_page_config(page_title="Mini Zoho Analytics", layout="wide")
st.title("📊 Mini Zoho Analytics Replica")
st.write("Upload data, filter, build dashboards, add formula columns, and save your layouts.")

if not os.path.exists("saved_views"):
    os.makedirs("saved_views")

uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.success("File uploaded successfully!")

    st.sidebar.header("Filters")

    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        min_date, max_date = df['Date'].min(), df['Date'].max()
        date_range = st.sidebar.date_input("Select Date Range", [min_date, max_date])
        if isinstance(date_range, list) and len(date_range) == 2:
            df = df[(df['Date'] >= pd.to_datetime(date_range[0])) & (df['Date'] <= pd.to_datetime(date_range[1]))]

    for col in df.select_dtypes(include='object').columns:
        unique_values = df[col].dropna().unique()
        selected_values = st.sidebar.multiselect(f"Select {col}", unique_values, default=unique_values)
        df = df[df[col].isin(selected_values)]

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

    st.subheader("🧮 Add Formula Column")
    with st.expander("Add New Formula Column"):
        new_col_name = st.text_input("New Column Name")
        formula_input = st.text_input("Enter formula using column names (e.g., Revenue * 0.1)")
        if st.button("Add Formula Column"):
            try:
                df[new_col_name] = pd.eval(formula_input, local_dict={'df': df, **{col: df[col] for col in df.columns}})
                st.success(f"Column '{new_col_name}' added successfully!")
            except Exception as e:
                st.error(f"Error in formula: {e}")

    st.subheader("🧮 Add Aggregate Formula KPI")
    with st.expander("Add Aggregate KPI"):
        agg_formula = st.text_input("Enter aggregate formula (e.g., SUM(Revenue), AVG(Sessions))")
        if st.button("Calculate KPI"):
            try:
                if agg_formula.startswith("SUM(") and agg_formula.endswith(")"):
                    col = agg_formula[4:-1]
                    value = df[col].sum()
                elif agg_formula.startswith("AVG(") and agg_formula.endswith(")"):
                    col = agg_formula[4:-1]
                    value = df[col].mean()
                elif agg_formula.startswith("MAX(") and agg_formula.endswith(")"):
                    col = agg_formula[4:-1]
                    value = df[col].max()
                elif agg_formula.startswith("MIN(") and agg_formula.endswith(")"):
                    col = agg_formula[4:-1]
                    value = df[col].min()
                else:
                    st.error("Unsupported formula format.")
                    value = None

                if value is not None:
                    st.metric(label=f"KPI: {agg_formula}", value=f"{value:,.2f}")
            except Exception as e:
                st.error(f"Error calculating KPI: {e}")

    st.subheader("📊 KPI Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Rows", len(df))
    if 'Revenue' in df.columns:
        col2.metric("Total Revenue", f"${df['Revenue'].sum():,.2f}")
    if 'Sessions' in df.columns:
        col3.metric("Total Sessions", f"{df['Sessions'].sum():,.0f}")

    st.subheader("🔍 Filtered Data Preview")
    st.dataframe(df, use_container_width=True)

    st.subheader("📈 Build Your Chart")
    chart_type = st.selectbox("Select Chart Type", ["Bar", "Line", "Pie", "Scatter"], key="chart_type_selectbox")
    numeric_columns = df.select_dtypes(include='number').columns.tolist()
    all_columns = df.columns.tolist()
    x_axis = st.selectbox("Select X-axis", options=all_columns, key="x_axis_selectbox")
    y_axis = st.selectbox("Select Y-axis", options=numeric_columns, key="y_axis_selectbox")

    if st.button("Generate Chart"):
        if chart_type == "Bar":
            fig = px.bar(df, x=x_axis, y=y_axis, title=f"{chart_type} Chart: {y_axis} vs {x_axis}")
        elif chart_type == "Line":
            fig = px.line(df, x=x_axis, y=y_axis, title=f"{chart_type} Chart: {y_axis} vs {x_axis}")
        elif chart_type == "Pie":
            fig = px.pie(df, names=x_axis, values=y_axis, title=f"{chart_type} Chart: {y_axis} by {x_axis}")
        elif chart_type == "Scatter":
            fig = px.scatter(df, x=x_axis, y=y_axis, title=f"{chart_type} Plot: {y_axis} vs {x_axis}")
        st.plotly_chart(fig, use_container_width=True)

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
        except FileNotFoundError:
            st.error("View not found. Please check the name.")
else:
    st.info("👈 Upload a CSV file to get started.")
