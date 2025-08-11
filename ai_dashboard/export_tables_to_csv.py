# ai_dashboard/export_tables_to_csv.py

import pandas as pd
from db_connection import get_connection
import os

# Tables you want to export
tables = [
    "Employees",
    "Jobs",
    "Departments",
    "Divisions",
    "Zone",
    "ShiftSetups",
    "ShiftSetupsEmployees",
    "ShiftTimes",
    "ShiftSetupsWeekDays",
    "ContractType",
    "Attendance",
    "AttendanceDetails",
    "Employee_Attendance_Schedule2023",
    "BasicSalarySheet",
    "PaySlip",
    "PaySlipMonthlyChange"
]

# Folder to save CSVs
EXPORT_DIR = "exports"
os.makedirs(EXPORT_DIR, exist_ok=True)

def export_table(table_name, conn):
    try:
        df = pd.read_sql(f"SELECT * FROM dbo.{table_name}", conn)
        csv_path = os.path.join(EXPORT_DIR, f"{table_name}.csv")
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        print(f"✅ Exported {table_name} to {csv_path} ({df.shape[0]} rows)")
    except Exception as e:
        print(f"❌ Failed to export {table_name}: {e}")

if __name__ == "__main__":
    conn = get_connection()
    if conn:
        for table in tables:
            export_table(table, conn)