import streamlit as st
import pandas as pd
import plotly.express as px

# ----------------------------
# 1️⃣ Page Configuration
# ----------------------------
st.set_page_config(page_title="Mini Zoho Analytics", layout="wide")
st.title("📊 Mini Zoho Analytics Replica")
st.write("Upload data, explore, and build dashboards interactively.")

# ----------------------------
# 2️⃣ File Upload
# ----------------------------
uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.success("File uploaded successfully!")
    
    # ----------------------------
    # 3️⃣ Data Preview
    # ----------------------------
    st.subheader("🔍 Data Preview")
    st.dataframe(df, use_container_width=True)

    # ----------------------------
    # 4️⃣ Chart Builder
    # ----------------------------
    st.subheader("📈 Build Your Chart")
    chart_type = st.selectbox("Select Chart Type", ["Bar", "Line", "Pie"])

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
else:
    st.info("👈 Upload a CSV file to get started.")

#---------------------------------
import streamlit as st
import pandas as pd
import plotly.express as px

st.title("Zoho Analytics Replica - Phase 2 Filters")

# Upload CSV
uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)

    st.subheader("Raw Data")
    st.dataframe(df)

    # --- FILTERS ---
    st.sidebar.header("Filters")

    # Example Date Filter
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        min_date, max_date = df['Date'].min(), df['Date'].max()
        date_range = st.sidebar.date_input("Select Date Range", [min_date, max_date])
        if isinstance(date_range, list) and len(date_range) == 2:
            df = df[(df['Date'] >= pd.to_datetime(date_range[0])) & (df['Date'] <= pd.to_datetime(date_range[1]))]

    # Example Category Filter
    for col in df.select_dtypes(include='object').columns:
        unique_values = df[col].dropna().unique()
        selected_values = st.sidebar.multiselect(f"Select {col}", unique_values, default=unique_values)
        df = df[df[col].isin(selected_values)]

    # Example Numeric Filter
    for col in df.select_dtypes(include='number').columns:
        min_val, max_val = df[col].min(), df[col].max()
        selected_range = st.sidebar.slider(f"Select {col} Range", float(min_val), float(max_val), (float(min_val), float(max_val)))
        df = df[df[col].between(selected_range[0], selected_range[1])]

    st.subheader("Filtered Data")
    st.dataframe(df)

    # Sample Plot
    st.subheader("Sample Plot")
    numeric_cols = df.select_dtypes(include='number').columns.tolist()
    if len(numeric_cols) >= 2:
        x_axis = st.selectbox("X-axis", numeric_cols, index=0)
        y_axis = st.selectbox("Y-axis", numeric_cols, index=1)
        fig = px.scatter(df, x=x_axis, y=y_axis, title=f"{y_axis} vs {x_axis}")
        st.plotly_chart(fig, use_container_width=True)

