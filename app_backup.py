
import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import pickle

from pathlib import Path

# ---------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="EPC Project Management",
    page_icon="🏗️",
    layout="wide"
)

# ---------------------------------
# 2. PROJECT FILE LOCATIONS
# ---------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent

DB_PATH = PROJECT_ROOT / "database" / "epc_projects.db"

MODEL_PATH = PROJECT_ROOT / "models" / "delay_prediction.pkl"


# ---------------------------------
# 3. LOAD PROJECT DATA
# ---------------------------------

@st.cache_data
def load_data():

    connection = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        "SELECT * FROM projects",
        connection
    )

    connection.close()

    return df


df = load_data()


# ---------------------------------
# 4. LOAD MACHINE LEARNING MODEL
# ---------------------------------

@st.cache_resource
def load_model():

    with open(MODEL_PATH, "rb") as file:
        model_data = pickle.load(file)

    return model_data


model_data = load_model()

model = model_data["model"]

features = model_data["features"]


# ---------------------------------
# 5. DASHBOARD TITLE
# ---------------------------------

st.title("🏗️ EPC Project Management Dashboard")

st.write(
    "Monitor engineering projects, "
    "budgets, performance and project delays."
)

st.divider()


# ---------------------------------
# 6. SIDEBAR FILTERS
# ---------------------------------

st.sidebar.title("Dashboard Filters")

departments = ["All"] + sorted(
    df["department"].unique().tolist()
)

selected_department = st.sidebar.selectbox(
    "Select Department",
    departments
)

project_status = st.sidebar.selectbox(
    "Select Project Status",
    ["All", "Delayed", "On Track"]
)


# ---------------------------------
# 7. FILTER DATA
# ---------------------------------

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


# ---------------------------------
# 8. PROJECT OVERVIEW
# ---------------------------------

st.subheader("Project Overview")

total_projects = len(filtered_df)

ongoing_projects = len(
    filtered_df[filtered_df["progress_pct"] < 100]
)

completed_projects = len(
    filtered_df[filtered_df["progress_pct"] >= 100]
)

delayed_projects = int(
    filtered_df["delayed"].sum()
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Projects",
    total_projects
)

col2.metric(
    "Ongoing Projects",
    ongoing_projects
)

col3.metric(
    "Completed Projects",
    completed_projects
)

col4.metric(
    "Delayed Projects",
    delayed_projects
)

st.divider()


# ---------------------------------
# 9. BUDGET ANALYSIS
# ---------------------------------

st.subheader("Budget Analysis")

total_budget = filtered_df["planned_budget"].sum()

total_spending = filtered_df["actual_spend"].sum()

remaining_budget = total_budget - total_spending

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Planned Budget",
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

budget_chart = pd.DataFrame({
    "Budget Type": ["Planned Budget", "Actual Spending"],
    "Amount": [total_budget, total_spending]
})

fig_budget = px.bar(
    budget_chart,
    x="Budget Type",
    y="Amount",
    title="Planned Budget vs Actual Spending",
    color="Budget Type",
    text_auto=".3s"
)

st.plotly_chart(
    fig_budget,
    use_container_width=True
)

st.divider()


# ---------------------------------
# 10. DEPARTMENT ANALYSIS
# ---------------------------------

st.subheader("Department Performance")

department_data = (
    filtered_df.groupby("department")
    ["progress_pct"]
    .mean()
    .reset_index()
)

fig_department = px.bar(
    department_data,
    x="department",
    y="progress_pct",
    title="Average Project Progress by Department",
    labels={
        "department": "Department",
        "progress_pct": "Average Progress (%)"
    },
    color="progress_pct",
    text_auto=".1f"
)

st.plotly_chart(
    fig_department,
    use_container_width=True
)

st.divider()


# ---------------------------------
# 11. PROJECT DELAY ANALYSIS
# ---------------------------------

st.subheader("Project Delay Analysis")

delay_counts = filtered_df["delayed"].value_counts()

delay_chart_data = pd.DataFrame({
    "Status": ["On Track", "Delayed"],
    "Count": [
        int(delay_counts.get(0, 0)),
        int(delay_counts.get(1, 0))
    ]
})

fig_delay = px.pie(
    delay_chart_data,
    names="Status",
    values="Count",
    title="Project Status Distribution",
    hole=0.4
)

st.plotly_chart(
    fig_delay,
    use_container_width=True
)

st.divider()


# ---------------------------------
# 12. PROJECT DETAILS TABLE
# ---------------------------------

st.subheader("Project Details")

display_columns = [
    "project_id",
    "project_name",
    "department",
    "planned_budget",
    "actual_spend",
    "progress_pct",
    "delayed"
]

st.dataframe(
    filtered_df[display_columns],
    use_container_width=True,
    hide_index=True
)



# ---------------------------------
# 13. MACHINE LEARNING PREDICTION
# ---------------------------------

st.divider()

st.subheader("🤖 AI-Based Project Delay Prediction")

st.write(
    "Select a project to estimate its risk of delay "
    "using our trained Random Forest model."
)

# Check whether projects are available after filtering

if len(filtered_df) == 0:

    st.warning(
        "No projects available for prediction "
        "with the selected filters."
    )

else:

    # Display only filtered project IDs

    selected_project = st.selectbox(
        "Choose Project ID",
        filtered_df["project_id"].tolist()
    )

    # Get the selected project from filtered data

    project = filtered_df[
        filtered_df["project_id"] == selected_project
    ].iloc[0]

    # Prepare input data for the ML model

    input_data = project[features].to_frame().T

    # Make prediction

    prediction = model.predict(input_data)[0]

    probability = model.predict_proba(input_data)[0]

    delayed_probability = probability[
        list(model.classes_).index(1)
    ]

    # Display prediction result

    if prediction == 1:

        st.error(
            "Prediction: Project is at Risk of Delay"
        )

    else:

        st.success(
            "Prediction: Project is Not at Risk of Delay"
        )

    st.metric(
        "Estimated Delay Risk",
        f"{delayed_probability * 100:.2f}%"
    )

    st.progress(float(delayed_probability))

    st.caption(
        "This probability is a model estimate based on "
        "synthetic demonstration data, not a verified "
        "real-world project risk."
    )


# ---------------------------------
# 14. DOWNLOAD REPORT
# ---------------------------------

st.divider()

st.subheader("Download Project Report")

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Project Data CSV",
    data=csv_data,
    file_name="epc_project_report.csv",
    mime="text/csv"
)

st.success("EPC Project Management Dashboard Loaded Successfully!")
