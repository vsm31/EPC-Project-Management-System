import sqlite3
import pandas as pd
from pathlib import Path

#find the main project folder
project_root = Path(__file__).resolve().parents[1]

#file locations
csv_path = project_root /"data" / "epc_projects.csv"

database_folder = project_root / "database"
database_folder.mkdir(exist_ok=True)

db_path = database_folder / "epc_projects.db"

#Read the CSV dataset
df = pd.read_csv(csv_path)

#connect to sqllite database
connection = sqlite3.connect(db_path)

#create a databse table
df.to_sql(
    "projects", 
    connection,
    if_exists="replace",
    index=False
)

#check total no of projects
result = pd.read_sql_query(
    "select count(*) as total_projects FROM projects", 
    connection
)

print(result)

#display delayed projects
delayed_projects = pd.read_sql_query(
    """
    select project_id, project_name, progress_pct
    From projects
    where delayed = 1
    Limit 10
    """,
    connection
)

print(delayed_projects)

connection.close()

print("Database created successfully!")

