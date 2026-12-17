import os
import sqlite3

from mcp.server import MCPServer

DB_PATH = "/tmp/hr.db"
EMPLOYEES = [
    (1111, "Gaurav", "Ram", 20, "Delhi"),
    (2222, "Krishiv", "Rohit", 16, "Gurugram"),
    (2244, "Neha", "Uttam", 18, "Noida"),
    (4444, "Krisha", "Ravi", 20, "Delhi"),
]


def init_db():
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS employees (
            employee_id INTEGER PRIMARY KEY, employee_name TEXT,
            manager_name TEXT, leaves_balance INTEGER, work_location TEXT)""")
        db.executemany("INSERT OR REPLACE INTO employees VALUES (?,?,?,?,?)", EMPLOYEES)


def find_employee(employee_id: int):
    with sqlite3.connect(DB_PATH) as db:
        db.row_factory = sqlite3.Row
        return db.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,)).fetchone()


mcp = MCPServer("hr-mcp")


@mcp.tool()
def get_leave_balance(employee_id: int) -> dict:
    """Get the leave balance of an employee. employee_id is mandatory."""
    row = find_employee(employee_id)
    if row is None:
        return {"error": f"No employee found with id {employee_id}"}
    return {"employee_id": employee_id, "employee_name": row["employee_name"],
            "leaves_balance": row["leaves_balance"]}


@mcp.tool()
def get_work_location(employee_id: int) -> dict:
    """Get the official work location of an employee. employee_id is mandatory."""
    row = find_employee(employee_id)
    if row is None:
        return {"error": f"No employee found with id {employee_id}"}
    return {"employee_id": employee_id, "employee_name": row["employee_name"],
            "work_location": row["work_location"]}


init_db()

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0",
            port=int(os.getenv("PORT", "8080")),
            stateless_http=True, json_response=True)
