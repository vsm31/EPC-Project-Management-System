import pandas as pd
import pickle

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, 
    classification_report,
    confusion_matrix
)

#local project folder
project_root = Path(__file__).resolve().parents[1]

#read dataset
df = pd.read_csv(
    project_root / "data" / "epc_projects.csv"
)

#select input features
features = [
    "schedule_gap",
    "budget_utilization_pct",
    "complexity_score",
    "team_size",
    "progress_pct",
    "elapsed_days",
    "planned_duration"
]

X = df[features]

#target variable
y = df["delayed"]

#Split data into training and testing

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

#Create the random forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42, 
    class_weight="balanced"
)

#Train the model
model.fit(X_train, y_train)

#make predictions
predictions = model.predict(X_test)

#evaluate the model
accuracy= accuracy_score(y_test, predictions)

print("Model tarining completed!")
print("Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, predictions))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

#save the trained model
models_folder = project_root / "models"
models_folder.mkdir(exist_ok=True)

model_path = models_folder / "delay_prediction.pkl"
with open(model_path, "wb") as file:
    pickle.dump(
        {
            "model": model,
            "features": features
        }, 
        file
    )

print("\nModel saved succesfully!")
print("Model path:", model_path)

