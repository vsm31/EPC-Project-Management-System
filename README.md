# 🏗️ EPC Project Management System

An AI-powered dashboard built using Python and Streamlit to monitor EPC projects, track budgets, and predict project delays.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://epc-project-management-system-aqs6puticxzbag7amzkqc8.streamlit.app/)

**Live Demo:** [EPC Project Management System](https://epc-project-management-system-aqs6puticxzbag7amzkqc8.streamlit.app/)

## 📸 Application Screenshots

### Project Dashboard
![Project Dashboard](screenshots/dashboard.png)

### Budget Analysis
![Budget Analysis](screenshots/budget_analysis.png)

### Delay Prediction
![Delay Prediction](screenshots/delay_prediction.png)

### Report Summary
![Report Summary](screenshots/report_summary.png)

## ✨ Features

- 📊 **Project Dashboard:** View project details and progress.
- 💰 **Budget Tracking:** Monitor planned and actual project costs.
- 🤖 **Delay Prediction:** Predict possible project delays using Machine Learning.
- 🔍 **Project Filters:** Filter projects based on department and status.
- 📈 **Data Visualization:** View project information through interactive charts.
- 📄 **PDF Reports:** Download project reports with charts.
- 📁 **CSV Export:** Download project data.
- 🌙 **Theme Options:** Switch between different display themes.

## 🛠️ Technologies Used

- **Python:** Main programming language used to build the application.
- **Streamlit:** Used to create the interactive web dashboard.
- **Pandas:** Used for data processing and manipulation.
- **Plotly:** Used to create interactive charts and visualizations.
- **SQLite:** Used to store and manage project data.
- **Scikit-learn:** Used to build and train the Machine Learning model.
- **ReportLab:** Used to generate downloadable PDF reports.

## 🤖 Machine Learning Model

The application uses a **Random Forest Classifier** from Scikit-learn to predict whether an EPC project is likely to be delayed.

**Model Details:**

- Algorithm: Random Forest Classifier
- Number of decision trees: 100
- Training and testing split: 80% training and 20% testing
- Target variable: `delayed`
- Class balancing: `class_weight="balanced"`

**Input Features:**

The model uses the following project-related information to make predictions:

- Schedule gap
- Budget utilization percentage
- Project complexity score
- Team size
- Project progress percentage
- Elapsed days
- Planned project duration

**Model Evaluation:**

The model is evaluated using:

- Accuracy
- Precision
- Recall
- F1-score
- Confusion Matrix

The trained model and its input feature list are saved in a Pickle (`.pkl`) file and loaded by the Streamlit application for predictions.

## 🚀 How to Run the Project

**1. Clone the repository**

```bash
git clone https://github.com/vsm31/EPC-Project-Management-System.git
```

**2. Open the project folder**

```bash
cd EPC-Project-Management-System
```

**3. Install the required libraries**

```bash
pip install -r requirements.txt
```

**4. Run the application**

```bash
streamlit run app.py
```

## 🎯 Project Objective

The main objective of this project is to make EPC project monitoring easier by providing project updates, budget analysis, interactive dashboards, and machine learning-based delay predictions in one place.

---

**Developed using Python, Machine Learning, and Streamlit.**