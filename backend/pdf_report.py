from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
import matplotlib.pyplot as plt
import seaborn as sns
import os

def generate_pdf_report(df, kpis, summary, charts_folder="charts", filename="dashboard_report.pdf"):
    """Generates a professional PDF report."""
    if not os.path.exists(charts_folder):
        os.makedirs(charts_folder)

    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # --- Title ---
    elements.append(Paragraph("📊 AI Dashboard Report", styles['Title']))
    elements.append(Spacer(1, 20))

    # --- KPIs Section ---
    elements.append(Paragraph("Key Performance Indicators", styles['Heading2']))
    kpi_data = [[k, str(v)] for k, v in kpis.items()]
    kpi_table = Table(kpi_data)
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('ALIGN', (0,0), (-1,-1), 'CENTER')
    ]))
    elements.append(kpi_table)
    elements.append(Spacer(1, 20))

    # --- AI Insights ---
    elements.append(Paragraph("AI Insights Summary", styles['Heading2']))
    elements.append(Paragraph(summary, styles['BodyText']))
    elements.append(Spacer(1, 20))

    # --- Auto Charts ---
    num_cols = df.select_dtypes(include='number').columns.tolist()
    cat_cols = df.select_dtypes(exclude='number').columns.tolist()

    for cat in cat_cols[:1]:
        for num in num_cols[:2]:
            plt.figure(figsize=(5,3))
            sns.barplot(data=df, x=cat, y=num)
            plt.title(f"{num} by {cat}")
            chart_path = os.path.join(charts_folder, f"{num}_by_{cat}.png")
            plt.tight_layout()
            plt.savefig(chart_path)
            plt.close()
            elements.append(Image(chart_path, width=400, height=250))
            elements.append(Spacer(1, 10))

    doc.build(elements)
    return filename
