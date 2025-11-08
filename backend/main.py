import os
import pandas as pd
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def analyze_csv(file):
    df = pd.read_csv(file)

    # Identify numeric and categorical columns
    numeric_cols = df.select_dtypes(include='number').columns.tolist()
    cat_cols = df.select_dtypes(exclude='number').columns.tolist()

    # Calculate KPIs
    kpis = {}
    for col in numeric_cols:
        kpis[f"Total {col}"] = round(df[col].sum(), 2)
        kpis[f"Average {col}"] = round(df[col].mean(), 2)

    # Prepare prompt for AI summary
    prompt = f"Analyze this dataset and summarize key business insights:\n\n{df.head(10).to_string()}"

    # --- Try Gemini AI ---
    try:
        model = genai.GenerativeModel("models/gemini-flash-latest")
        response = model.generate_content(prompt)
        summary = response.text if response else "No summary generated."
        print("✅ AI summary generated successfully!")
    except Exception as e1:
        print(f"⚠️ Flash model unavailable, trying Pro model... {e1}")
        try:
            model = genai.GenerativeModel("models/gemini-pro-latest")
            response = model.generate_content(prompt)
            summary = response.text if response else "No summary generated."
            print("✅ AI summary generated with Pro model!")
        except Exception as e2:
            print(f"❌ Gemini summary generation failed: {e2}")
            # --- Local Fallback Summary ---
            summary = generate_local_summary(df, numeric_cols, cat_cols)

    return {
        "data": df,
        "numeric_cols": numeric_cols,
        "cat_cols": cat_cols,
        "kpis": kpis,
        "summary": summary
    }

def generate_local_summary(df, numeric_cols, cat_cols):
    """Fallback summary if Gemini API fails"""
    summary = f"Dataset has {len(df)} rows and {len(df.columns)} columns. "
    if numeric_cols:
        summary += f"Key numeric fields: {', '.join(numeric_cols)}. "
        for col in numeric_cols[:2]:
            summary += f"Average {col} = {round(df[col].mean(), 2)}. "
    if cat_cols:
        summary += f"Main categories: {', '.join(cat_cols[:3])}. "
    summary += "Insights generated locally (Gemini unavailable)."
    return summary

if __name__ == "__main__":
    print("✅ Backend test running...")
    result = analyze_csv("sample.csv") if os.path.exists("sample.csv") else {
        "kpis": {},
        "summary": "No sample file found."
    }
    print("KPIs:", result["kpis"])
    print("Summary:", result["summary"])
