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
