
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
import pandas as pd
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt
from backend.main import analyze_csv

# --- Page Config ---
st.set_page_config(page_title="InsightCraft - AI Dashboard Generator", layout="wide")
st.title("📊 InsightCraft: AI-Powered Dashboard Generator")

# --- File Upload ---
uploaded_file = st.file_uploader("📂 Upload your CSV file", type=["csv"])

if uploaded_file:
    try:
        # Analyze CSV using backend
        result = analyze_csv(uploaded_file)
        df = result["data"]

        st.success("✅ File uploaded and analyzed successfully!")

        # --- Data Preview ---
        st.subheader("🔍 Data Preview")
        st.dataframe(df.head())

        # --- Sidebar Filters ---
        st.sidebar.header("🔎 Filter Your Data")
        for col in result["cat_cols"]:
            unique_vals = df[col].unique().tolist()
            selected = st.sidebar.multiselect(f"Filter by {col}", unique_vals)
            if selected:
                df = df[df[col].isin(selected)]

        # --- KPIs ---
        st.subheader("📈 Key Performance Indicators")
        cols = st.columns(3)
        for i, (metric, value) in enumerate(result["kpis"].items()):
            cols[i % 3].metric(metric, value)

        # --- Chart Generation ---
        st.subheader("📊 Auto Data Visualizations")
        cat_cols = result["cat_cols"]
        num_cols = result["numeric_cols"]

        if not num_cols:
            st.warning("⚠️ No numeric columns detected — charts unavailable.")
        else:
            chart_type = st.selectbox("Choose Chart Type", ["Bar", "Line", "Pie", "Scatter", "Correlation Heatmap"])

            if chart_type in ["Bar", "Line", "Pie", "Scatter"]:
                x_col = st.selectbox("Select X-axis", cat_cols + num_cols)
                y_col = st.selectbox("Select Y-axis", num_cols)

                if chart_type == "Bar":
                    fig = px.bar(df, x=x_col, y=y_col, title=f"{y_col} by {x_col}")
                elif chart_type == "Line":
                    fig = px.line(df, x=x_col, y=y_col, title=f"{y_col} over {x_col}")
                elif chart_type == "Pie":
                    fig = px.pie(df, names=x_col, values=y_col, title=f"{y_col} Distribution by {x_col}")
                elif chart_type == "Scatter":
                    fig = px.scatter(df, x=x_col, y=y_col, color=x_col, title=f"{y_col} vs {x_col}")

                st.plotly_chart(fig, use_container_width=True)

            elif chart_type == "Correlation Heatmap":
                corr = df[num_cols].corr()
                fig, ax = plt.subplots(figsize=(6, 4))
                sns.heatmap(corr, annot=True, cmap="Blues", ax=ax)
                st.pyplot(fig)

        # --- AI Insights ---
        st.subheader("🧠 AI Insights (Powered by Gemini)")
        with st.spinner("Generating smart insights..."):
            st.markdown("### 🧩 Key Findings")
            st.write(result["summary"])

        # --- Export Options ---
        st.subheader("📤 Export Options")
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("⬇️ Download Cleaned Data (CSV)", csv, "filtered_data.csv", "text/csv")

    except Exception as e:
        st.error(f"❌ Error processing file: {e}")
else:
    st.info("👆 Upload a CSV file to generate your dashboard automatically.")
