import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import pickle

from pathlib import Path
from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak,
    KeepTogether
)


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="EPC Project Management",
    page_icon="🏗️",
    layout="wide"
)


# ==========================================
# 2. PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent

DB_PATH = PROJECT_ROOT / "database" / "epc_projects.db"

MODEL_PATH = PROJECT_ROOT / "Models" / "delay_prediction.pkl"


# ==========================================
# 3. THEME SETTINGS
# ==========================================

if "app_theme" not in st.session_state:
    st.session_state.app_theme = "Mixed Mode"


theme_colors = {

    "Light Mode": {
        "background": "#F5F7FB",
        "card": "#FFFFFF",
        "text": "#172033",
        "sidebar": "#FFFFFF",
        "sidebar_text": "#172033",
        "border": "#E5EAF2"
    },

    "Dark Mode": {
        "background": "#101827",
        "card": "#1E293B",
        "text": "#F1F5F9",
        "sidebar": "#0B1220",
        "sidebar_text": "#F1F5F9",
        "border": "#334155"
    },

    "Mixed Mode": {
        "background": "#F5F7FB",
        "card": "#FFFFFF",
        "text": "#172033",
        "sidebar": "#14213D",
        "sidebar_text": "#FFFFFF",
        "border": "#E5EAF2"
    }
}


current_theme = theme_colors[st.session_state.app_theme]

chart_template = (
    "plotly_dark"
    if st.session_state.app_theme == "Dark Mode"
    else "plotly_white"
)

chart_background = current_theme["card"]


# ==========================================
# 4. DYNAMIC DASHBOARD STYLING
# ==========================================

st.markdown(f"""
<style>

/* MAIN APPLICATION */

.stApp {{
    background-color: {current_theme["background"]} !important;
    color: {current_theme["text"]} !important;
}}

.block-container {{
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}}

h1, h2, h3, h4, p, label {{
    color: {current_theme["text"]};
}}

/* STREAMLIT HEADER AND TOOLBAR */

header[data-testid="stHeader"] {{
    background-color: #FFFFFF !important;
    color: #172033 !important;
}}

header[data-testid="stHeader"] button {{
    color: #172033 !important;
    background-color: transparent !important;
}}

header[data-testid="stHeader"] svg {{
    fill: #172033 !important;
    color: #172033 !important;
}}

[data-testid="stToolbar"] {{
    background-color: #FFFFFF !important;
    color: #172033 !important;
}}

[data-testid="stToolbar"] button {{
    color: #172033 !important;
}}

[data-testid="stDeployButton"] {{
    visibility: visible !important;
    opacity: 1 !important;
    display: flex !important;
}}

[data-testid="stDeployButton"] button {{
    color: #172033 !important;
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    opacity: 1 !important;
}}

/* SIDEBAR */

[data-testid="stSidebar"] {{
    background-color: {current_theme["sidebar"]} !important;
}}

[data-testid="stSidebar"] > div:first-child {{
    background-color: {current_theme["sidebar"]} !important;
}}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] span {{
    color: {current_theme["sidebar_text"]} !important;
}}

/* SIDEBAR SELECTBOX CONTAINER */

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] {{
    background-color: #FFFFFF !important;
    border-radius: 8px !important;
    border-color: #CBD5E1 !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [role="combobox"] {{
    background-color: #FFFFFF !important;
    color: #172033 !important;
    -webkit-text-fill-color: #172033 !important;
}}

/* SELECTED DROPDOWN VALUE */

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] div {{
    color: #172033 !important;
    -webkit-text-fill-color: #172033 !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] span {{
    color: #172033 !important;
    -webkit-text-fill-color: #172033 !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] input {{
    color: #172033 !important;
    -webkit-text-fill-color: #172033 !important;
    background-color: #FFFFFF !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] svg {{
    fill: #172033 !important;
    color: #172033 !important;
}}

/* DROPDOWN OPTIONS */

[data-baseweb="popover"] {{
    background-color: #FFFFFF !important;
}}

[data-baseweb="popover"] [role="listbox"] {{
    background-color: #FFFFFF !important;
}}

[data-baseweb="popover"] [role="option"] {{
    background-color: #FFFFFF !important;
    color: #172033 !important;
}}

[data-baseweb="popover"] [role="option"] * {{
    color: #172033 !important;
    -webkit-text-fill-color: #172033 !important;
}}

[data-baseweb="popover"] [role="option"]:hover {{
    background-color: #DBEAFE !important;
}}

/* KPI CARDS */

div[data-testid="stMetric"] {{
    background-color: {current_theme["card"]};
    border: 1px solid {current_theme["border"]};
    padding: 16px;
    border-radius: 12px;
    box-shadow: 0 3px 12px rgba(20, 33, 61, 0.05);
}}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricValue"] {{
    color: {current_theme["text"]} !important;
}}

div[data-testid="stMetricValue"] {{
    font-weight: 750;
}}

/* CHART CONTAINERS */

div[data-testid="stPlotlyChart"] {{
    background-color: {current_theme["card"]};
    padding: 12px;
    border-radius: 12px;
    border: 1px solid {current_theme["border"]};
}}

/* DOWNLOAD BUTTONS */

.stDownloadButton button {{
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border-radius: 8px;
    border: none;
    padding: 10px 20px;
    font-weight: 600;
}}

.stDownloadButton button:hover {{
    background-color: #1D4ED8 !important;
    color: #FFFFFF !important;
}}

/* GENERAL BUTTONS */

.stButton button {{
    border-radius: 8px;
}}

/* DIVIDERS */

hr {{
    border-color: {current_theme["border"]};
}}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 5. LOAD DATABASE
# ==========================================

@st.cache_data
def load_data():

    connection = sqlite3.connect(DB_PATH)

    try:
        data = pd.read_sql_query(
            "SELECT * FROM projects",
            connection
        )
    finally:
        connection.close()

    return data


try:

    df = load_data()

except Exception as e:

    st.error(f"Database loading error: {e}")
    st.stop()


if df.empty:

    st.warning("No project records found.")
    st.stop()


# ==========================================
# 6. LOAD ML MODEL
# ==========================================

@st.cache_resource
def load_model():

    with open(MODEL_PATH, "rb") as file:
        return pickle.load(file)


try:

    model_data = load_model()

    model = model_data["model"]

    features = model_data["features"]

except Exception as e:

    st.error(f"Model loading error: {e}")
    st.stop()


# ==========================================
# 7. CREATE CHARTS
# ==========================================

def create_charts(data):

    charts = []

    # BUDGET CHART

    budget_data = pd.DataFrame({
        "Budget Type": [
            "Planned Budget",
            "Actual Spending"
        ],
        "Amount": [
            data["planned_budget"].sum(),
            data["actual_spend"].sum()
        ]
    })

    fig_budget = px.bar(
        budget_data,
        x="Budget Type",
        y="Amount",
        color="Budget Type",
        text_auto=".3s",
        color_discrete_sequence=[
            "#2563EB",
            "#14B8A6"
        ],
        title="Planned Budget vs Actual Spending"
    )

    fig_budget.update_layout(
        template=chart_template,
        height=400,
        showlegend=False,
        paper_bgcolor=chart_background,
        plot_bgcolor=chart_background,
        font=dict(
            color=current_theme["text"],
            family="Arial"
        )
    )

    charts.append(("Budget Analysis", fig_budget))


    # DEPARTMENT CHART

    department_data = (
        data.groupby("department")["progress_pct"]
        .mean()
        .reset_index()
    )

    fig_department = px.bar(
        department_data,
        x="department",
        y="progress_pct",
        color="progress_pct",
        text_auto=".1f",
        color_continuous_scale="Blues",
        title="Average Project Progress by Department"
    )

    fig_department.update_layout(
        template=chart_template,
        height=400,
        paper_bgcolor=chart_background,
        plot_bgcolor=chart_background,
        font=dict(
            color=current_theme["text"],
            family="Arial"
        )
    )

    fig_department.update_yaxes(range=[0, 100])

    charts.append(("Department Performance", fig_department))


    # PROJECT STATUS CHART

    delay_data = pd.DataFrame({
        "Status": ["On Track", "Delayed"],
        "Count": [
            int((data["delayed"] == 0).sum()),
            int((data["delayed"] == 1).sum())
        ]
    })

    fig_delay = px.pie(
        delay_data,
        names="Status",
        values="Count",
        hole=0.5,
        color="Status",
        color_discrete_map={
            "On Track": "#14B8A6",
            "Delayed": "#EF4444"
        },
        title="Project Status Distribution"
    )

    fig_delay.update_layout(
        template=chart_template,
        height=400,
        paper_bgcolor=chart_background,
        plot_bgcolor=chart_background,
        font=dict(
            color=current_theme["text"],
            family="Arial"
        )
    )

    charts.append(("Project Status", fig_delay))


    # INDIVIDUAL PROJECT PROGRESS

    fig_progress = px.bar(
        data,
        x="project_name",
        y="progress_pct",
        color="delayed",
        color_discrete_map={
            0: "#14B8A6",
            1: "#EF4444"
        },
        title="Individual Project Progress"
    )

    fig_progress.update_layout(
        template=chart_template,
        height=450,
        paper_bgcolor=chart_background,
        plot_bgcolor=chart_background,
        xaxis_title="Project",
        yaxis_title="Progress (%)",
        font=dict(
            color=current_theme["text"],
            family="Arial"
        )
    )

    fig_progress.update_yaxes(range=[0, 100])

    charts.append(("Individual Project Progress", fig_progress))

    return charts


# ==========================================
# 8. PDF REPORT GENERATION
# ==========================================

def generate_pdf_report(data, charts, department, status):

    pdf_buffer = BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=25,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=19,
        leading=22,
        textColor=colors.HexColor("#14213D"),
        alignment=TA_CENTER,
        spaceAfter=5
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=9,
        leading=12,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=5
    )

    normal_style = ParagraphStyle(
        "CompactNormal",
        parent=styles["Normal"],
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#334155")
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#2563EB"),
        spaceBefore=7,
        spaceAfter=6
    )

    elements = []


    # --------------------------------------
    # REPORT HEADING
    # --------------------------------------

    elements.append(
        Paragraph(
            "EPC PROJECT MANAGEMENT REPORT",
            title_style
        )
    )

    elements.append(
        Paragraph(
            "Project Performance and Financial Analysis",
            subtitle_style
        )
    )

    elements.append(
        Paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            normal_style
        )
    )

    elements.append(
        Paragraph(
            f"Department: {department} | Status: {status}",
            normal_style
        )
    )

    elements.append(Spacer(1, 7))


    # --------------------------------------
    # PROJECT OVERVIEW
    # --------------------------------------

    elements.append(
        Paragraph("1. Project Overview", heading_style)
    )

    total = len(data)

    ongoing = len(data[data["progress_pct"] < 100])

    completed = len(data[data["progress_pct"] >= 100])

    delayed = int(data["delayed"].sum())

    kpi_data = [
        ["Total Projects", "Ongoing", "Completed", "Delayed"],
        [str(total), str(ongoing), str(completed), str(delayed)]
    ]

    kpi_table = Table(
        kpi_data,
        colWidths=[190, 190, 190, 190]
    )

    kpi_table.setStyle(
        TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#14213D")),

            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("BACKGROUND", (0, 1), (-1, 1),
             colors.HexColor("#EFF6FF")),

            ("TEXTCOLOR", (0, 1), (-1, 1),
             colors.HexColor("#14213D")),

            ("ALIGN", (0, 0), (-1, -1), "CENTER"),

            ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),

            ("FONTSIZE", (0, 0), (-1, -1), 9),

            ("TOPPADDING", (0, 0), (-1, -1), 6),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),

            ("BOX", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#CBD5E1"))
        ])
    )

    elements.append(kpi_table)

    elements.append(Spacer(1, 8))


    # --------------------------------------
    # FINANCIAL SUMMARY
    # --------------------------------------

    elements.append(
        Paragraph("2. Financial Summary", heading_style)
    )

    planned = data["planned_budget"].sum()

    spent = data["actual_spend"].sum()

    remaining = planned - spent

    financial_data = [
        ["Financial Metric", "Amount (INR)"],
        ["Planned Budget", f"{planned:,.2f}"],
        ["Actual Spending", f"{spent:,.2f}"],
        ["Remaining Budget", f"{remaining:,.2f}"]
    ]

    financial_table = Table(
        financial_data,
        colWidths=[380, 380]
    )

    financial_table.setStyle(
        TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#2563EB")),

            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

            ("FONTSIZE", (0, 0), (-1, -1), 8),

            ("BACKGROUND", (0, 1), (-1, -1),
             colors.HexColor("#F1F5F9")),

            ("TEXTCOLOR", (0, 1), (-1, -1),
             colors.HexColor("#172033")),

            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#CBD5E1")),

            ("ALIGN", (1, 0), (1, -1), "RIGHT"),

            ("TOPPADDING", (0, 0), (-1, -1), 4),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 4)
        ])
    )

    elements.append(financial_table)


    # --------------------------------------
    # COMPACT DASHBOARD CHARTS
    # --------------------------------------

    elements.append(PageBreak())

    elements.append(
        Paragraph("3. Dashboard Analytics", heading_style)
    )

    chart_cells = []

    for chart_title, figure in charts:

        image_buffer = BytesIO(
            figure.to_image(
                format="png",
                width=900,
                height=420,
                scale=1
            )
        )

        chart_image = Image(
            image_buffer,
            width=365,
            height=170
        )

        chart_heading = Paragraph(
            chart_title,
            ParagraphStyle(
                "CompactChartHeading",
                parent=styles["Heading3"],
                fontSize=9,
                leading=11,
                textColor=colors.HexColor("#2563EB"),
                spaceAfter=3
            )
        )

        chart_cells.append([
            chart_heading,
            chart_image
        ])


    # Arrange charts in two columns

    chart_table = Table(
        [
            [chart_cells[0], chart_cells[1]],
            [chart_cells[2], chart_cells[3]]
        ],
        colWidths=[380, 380]
    )

    chart_table.setStyle(
        TableStyle([

            ("VALIGN", (0, 0), (-1, -1), "TOP"),

            ("ALIGN", (0, 0), (-1, -1), "CENTER"),

            ("LEFTPADDING", (0, 0), (-1, -1), 5),

            ("RIGHTPADDING", (0, 0), (-1, -1), 5),

            ("TOPPADDING", (0, 0), (-1, -1), 4),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ])
    )

    elements.append(chart_table)


    # --------------------------------------
    # PROJECT DETAILS
    # --------------------------------------

    elements.append(PageBreak())

    elements.append(
        Paragraph("4. Project Details", heading_style)
    )

    columns = [
        "project_id",
        "project_name",
        "department",
        "planned_budget",
        "actual_spend",
        "progress_pct",
        "delayed"
    ]

    table_data = [[
        "Project ID",
        "Project Name",
        "Department",
        "Planned Budget",
        "Actual Spend",
        "Progress",
        "Status"
    ]]

    for _, row in data[columns].iterrows():

        project_status_text = (
            "Delayed" if row["delayed"] == 1 else "On Track"
        )

        table_data.append([
            str(row["project_id"]),
            str(row["project_name"]),
            str(row["department"]),
            f"{row['planned_budget']:,.0f}",
            f"{row['actual_spend']:,.0f}",
            f"{row['progress_pct']:.1f}%",
            project_status_text
        ])

    project_table = Table(
        table_data,
        colWidths=[65, 155, 105, 105, 105, 65, 75],
        repeatRows=1
    )

    project_table.setStyle(
        TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#14213D")),

            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

            ("FONTSIZE", (0, 0), (-1, -1), 6.5),

            ("GRID", (0, 0), (-1, -1), 0.4,
             colors.HexColor("#CBD5E1")),

            ("ALIGN", (0, 0), (-1, -1), "CENTER"),

            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            ("LEFTPADDING", (0, 0), (-1, -1), 3),

            ("RIGHTPADDING", (0, 0), (-1, -1), 3),

            ("TOPPADDING", (0, 0), (-1, -1), 3),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F1F5F9")])
        ])
    )

    elements.append(project_table)


    # --------------------------------------
    # FOOTER
    # --------------------------------------

    def add_footer(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 7)

        canvas.setFillColor(
            colors.HexColor("#64748B")
        )

        canvas.drawString(
            25,
            16,
            "EPC Project Management | Project Report"
        )

        canvas.drawRightString(
            landscape(A4)[0] - 25,
            16,
            f"Page {doc.page}"
        )

        canvas.restoreState()


    document.build(
        elements,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    pdf_buffer.seek(0)

    return pdf_buffer.getvalue()


# ==========================================
# 9. SIDEBAR AND NAVIGATION
# ==========================================

st.sidebar.markdown("# 🏗️ EPC Manager")

st.sidebar.caption("PROJECT INTELLIGENCE PLATFORM")

st.sidebar.divider()


# DASHBOARD FILTERS

st.sidebar.subheader("Dashboard Filters")

departments = ["All"] + sorted(
    df["department"].dropna().unique().tolist()
)

selected_department = st.sidebar.selectbox(
    "Department",
    departments
)

project_status = st.sidebar.selectbox(
    "Project Status",
    ["All", "Delayed", "On Track"]
)

st.sidebar.divider()


# NAVIGATION

st.sidebar.subheader("Navigation")

page = st.sidebar.radio(
    "Select Page",
    [
        "Dashboard",
        "Project Details",
        "AI Delay Prediction",
        "Reports"
    ],
    label_visibility="collapsed"
)


# THEME SELECTOR

st.sidebar.divider()

st.sidebar.subheader("🎨 Appearance")

selected_theme = st.sidebar.selectbox(
    "Choose Dashboard Theme",
    ["Light Mode", "Dark Mode", "Mixed Mode"],
    index=[
        "Light Mode",
        "Dark Mode",
        "Mixed Mode"
    ].index(st.session_state.app_theme),
    key="theme_selector"
)

if selected_theme != st.session_state.app_theme:

    st.session_state.app_theme = selected_theme

    st.rerun()


# ==========================================
# 10. FILTER PROJECT DATA
# ==========================================

filtered_df = df.copy()

if selected_department != "All":

    filtered_df = filtered_df[
        filtered_df["department"] == selected_department
    ]

if project_status == "Delayed":

    filtered_df = filtered_df[
        filtered_df["delayed"] == 1
    ]

elif project_status == "On Track":

    filtered_df = filtered_df[
        filtered_df["delayed"] == 0
    ]


# ==========================================
# 11. DASHBOARD HEADER AND METRICS
# ==========================================

st.title("EPC Project Management")

st.write(
    "Monitor engineering projects, budgets, "
    "performance and project delays."
)

st.caption(
    f"Department: {selected_department} | "
    f"Status: {project_status}"
)

st.divider()

total_projects = len(filtered_df)

ongoing_projects = len(
    filtered_df[filtered_df["progress_pct"] < 100]
)

completed_projects = len(
    filtered_df[filtered_df["progress_pct"] >= 100]
)

delayed_projects = int(filtered_df["delayed"].sum())

total_budget = filtered_df["planned_budget"].sum()

total_spending = filtered_df["actual_spend"].sum()

remaining_budget = total_budget - total_spending


# ==========================================
# 12. DASHBOARD PAGE
# ==========================================

if page == "Dashboard":

    st.subheader("Project Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Projects", total_projects)

    col2.metric("Ongoing Projects", ongoing_projects)

    col3.metric("Completed Projects", completed_projects)

    col4.metric("Delayed Projects", delayed_projects)

    st.divider()

    st.subheader("Financial Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Planned Budget",
        f"₹{total_budget / 10000000:.2f} Cr"
    )

    col2.metric(
        "Actual Spending",
        f"₹{total_spending / 10000000:.2f} Cr"
    )

    col3.metric(
        "Remaining Budget",
        f"₹{remaining_budget / 10000000:.2f} Cr"
    )

    st.divider()

    if filtered_df.empty:

        st.warning("No projects match your selected filters.")

    else:

        charts = create_charts(filtered_df)

        for chart_title, figure in charts:

            st.subheader(chart_title)

            st.plotly_chart(
                figure,
                width="stretch"
            )


# ==========================================
# 13. PROJECT DETAILS PAGE
# ==========================================

elif page == "Project Details":

    st.subheader("Project Details")

    if filtered_df.empty:

        st.warning("No projects available.")

    else:

        display_columns = [
            "project_id",
            "project_name",
            "department",
            "planned_budget",
            "actual_spend",
            "progress_pct",
            "delayed"
        ]

        display_df = filtered_df[display_columns].copy()

        display_df["delayed"] = display_df["delayed"].map({
            0: "On Track",
            1: "Delayed"
        })

        st.dataframe(
            display_df,
            width="stretch",
            hide_index=True
        )


# ==========================================
# 14. AI DELAY PREDICTION PAGE
# ==========================================

elif page == "AI Delay Prediction":

    st.subheader("AI-Based Project Delay Prediction")

    st.write(
        "Select a project to estimate its delay risk "
        "using the Random Forest model."
    )

    if filtered_df.empty:

        st.warning("No projects available for prediction.")

    else:

        selected_project = st.selectbox(
            "Choose Project ID",
            filtered_df["project_id"].tolist()
        )

        project = filtered_df[
            filtered_df["project_id"] == selected_project
        ].iloc[0]

        input_data = project[features].to_frame().T

        prediction = model.predict(input_data)[0]

        probabilities = model.predict_proba(input_data)[0]

        delayed_probability = probabilities[
            list(model.classes_).index(1)
        ]

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### Project Information")

            st.write(f"Project: {project['project_name']}")

            st.write(f"Department: {project['department']}")

            st.write(f"Progress: {project['progress_pct']}%")

        with col2:

            st.markdown("### Prediction Result")

            if prediction == 1:

                st.error("Project is at Risk of Delay")

            else:

                st.success("Project is Not Predicted to be Delayed")

            st.metric(
                "Estimated Delay Risk",
                f"{delayed_probability * 100:.2f}%"
            )

            st.progress(float(delayed_probability))

        st.caption(
            "This is a model estimate based on demonstration data, "
            "not a verified real-world project risk assessment."
        )


# ==========================================
# 15. REPORTS PAGE
# ==========================================

elif page == "Reports":

    st.subheader("Project Reports and Downloads")

    st.write(
        "Download project data or generate a professional "
        "PDF report containing charts and project information."
    )

    st.divider()

    if filtered_df.empty:

        st.warning(
            "No project data available. Change the filters first."
        )

    else:

        st.markdown("### Report Summary")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Projects", total_projects)

        col2.metric("Completed", completed_projects)

        col3.metric("Delayed", delayed_projects)

        col4.metric(
            "Departments",
            filtered_df["department"].nunique()
        )

        st.divider()


        # CSV DOWNLOAD

        st.markdown("### 1. Download Project Data")

        csv_data = filtered_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📊 Download CSV Data",
            data=csv_data,
            file_name="EPC_Project_Data.csv",
            mime="text/csv",
            width="stretch"
        )

        st.divider()


        # PDF GENERATION

        st.markdown("### 2. Professional PDF Report")

        st.write(
            "The PDF contains project statistics, financial summaries, "
            "four dashboard charts and detailed project records."
        )

        if st.button(
            "Generate PDF Report",
            type="primary",
            width="stretch"
        ):

            with st.spinner("Generating PDF report..."):

                try:

                    report_charts = create_charts(filtered_df)

                    pdf_data = generate_pdf_report(
                        filtered_df,
                        report_charts,
                        selected_department,
                        project_status
                    )

                    st.session_state["generated_pdf"] = pdf_data

                    st.session_state["pdf_filter"] = (
                        selected_department,
                        project_status
                    )

                    st.session_state["pdf_theme"] = (
                        st.session_state.app_theme
                    )

                except Exception as e:

                    st.error(f"PDF generation failed: {e}")


        # PDF DOWNLOAD

        current_filter = (
            selected_department,
            project_status
        )

        current_theme_name = st.session_state.app_theme

        if (
            "generated_pdf" in st.session_state
            and st.session_state.get("pdf_filter") == current_filter
            and st.session_state.get("pdf_theme") == current_theme_name
        ):

            st.success("PDF report generated successfully!")

            st.download_button(
                label="📄 Download Professional PDF Report",
                data=st.session_state["generated_pdf"],
                file_name="EPC_Project_Performance_Report.pdf",
                mime="application/pdf",
                width="stretch"
            )

        elif "generated_pdf" in st.session_state:

            st.info(
                "Your filters or theme have changed. "
                "Generate a new PDF to download the updated report."
            )


# ==========================================
# 16. FOOTER
# ==========================================

st.divider()

st.caption(
    "EPC Project Management System | "
    "Powered by Python, Streamlit, SQLite and Random Forest"
)