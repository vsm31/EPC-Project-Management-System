import pandas as pd
import numpy as np
from pathlib import Path

#create a fixed random generator
np.random.seed(42)

#number of sample projects
number_of_projects = 300

departments = [
    "Engineering", 
    "Procurement", 
    "Construction",
    "Electrical",
    "Mechanical",
    "Quality control"
]

project_names = [
    "Oil Refinery",
    "Power Plant",
    "Pipeline Installment",
    "Water Treatment Plant",
    "Chemical Plant",
    "Solar power facility",
    "Gas Processing Plant"
]

data = []

for i in range(number_of_projects):
    planned_budget = np.random.randint(50, 500) * 100000
    planned_duration = np.random.randint(120, 900)

    elapsed_days = np.random.randint(
        20, planned_duration + 1
    )

    expected_progress = (
        elapsed_days / planned_duration
    ) * 100

    progress_pct = np.clip(
        expected_progress + np.random.normal(0,15),
        0, 
        100
    )

    team_size = np.random.randint(10, 150)

    complexity_score = np.random.randint(1,4)

    department = np.random.choice(departments)

    project_name = np.random.choice(project_names)

    schedule_gap = progress_pct - expected_progress

    budget_utilization = np.clip(
        progress_pct + np.random.normal(5,15), 
        5, 
        130
    )

    actual_spend = (
        planned_budget * budget_utilization / 100
    )

    delayed = int(
        schedule_gap < -15
        or budget_utilization > expected_progress + 25
        or (
            complexity_score == 3
            and progress_pct < 50
        )
    )

    data.append({
        "project_id": f"EPC-{i+1:03d}",
        "project_name": project_name,
        "department": department, 
        "planned_budget": planned_budget,
        "actual_spend": round(actual_spend, 2), 
        "progress_pct": round(progress_pct, 2), 
        "planned_duration": planned_duration, 
        "elapsed_days": elapsed_days,
        "team_size": team_size,
        "complexity_score": complexity_score,
        "schedule_gap": round(schedule_gap, 2),
        "budget_utilization_pct": round(budget_utilization,2),
        "delayed": delayed
   
})

#convert the list into a dataframe

df = pd.DataFrame(data)

#save the dataset
project_root = Path(__file__).resolve().parents[1]

data_folder = project_root / "data"
data_folder.mkdir(exist_ok=True)

file_path = data_folder / "epc_projects.csv"

df.to_csv(file_path, index=False)

print("Dataset generated succesfully!")
print("Total projects:", len(df))
print("Delayed_projects:", df["delayed"].sum())
print("Dataset saved at:", file_path)

print(df.head())
