import os
import sqlite3

from mcp.server import MCPServer

DB_PATH = "/tmp/it.db"
EMPLOYEES = [
    (1111, "Gaurav", 1, 0),
    (2222, "Krishiv", 1, 0),
    (2244, "Neha", 0, 0),
    (4444, "Krisha", 0, 0),
]


def connect():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS assets (
            employee_id INTEGER PRIMARY KEY, employee_name TEXT,
            count_of_laptops INTEGER, count_of_monitors INTEGER)""")
        db.execute("""CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT, employee_id INTEGER,
            item TEXT, status TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        db.executemany("INSERT OR IGNORE INTO assets VALUES (?,?,?,?)", EMPLOYEES)


def find_employee(db, employee_id: int):
    return db.execute("SELECT * FROM assets WHERE employee_id = ?", (employee_id,)).fetchone()


def not_found(employee_id: int) -> dict:
    return {"error": f"No employee found with id {employee_id}"}


def submit_order(employee_id: int, item: str) -> dict:
    with connect() as db:
        row = find_employee(db, employee_id)
        if row is None:
            return not_found(employee_id)
        order_id = db.execute(
            "INSERT INTO orders (employee_id, item, status) VALUES (?, ?, 'submitted')",
            (employee_id, item)).lastrowid
    return {"order_id": order_id, "employee_id": employee_id,
            "employee_name": row["employee_name"], "item": item, "status": "submitted"}


mcp = MCPServer("it-mcp")


@mcp.tool()
def get_laptop_count(employee_id: int) -> dict:
    """Get how many laptops an employee has. employee_id is mandatory."""
    with connect() as db:
        row = find_employee(db, employee_id)
    if row is None:
        return not_found(employee_id)
    return {"employee_id": employee_id, "employee_name": row["employee_name"],
            "count_of_laptops": row["count_of_laptops"]}


@mcp.tool()
def get_monitor_count(employee_id: int) -> dict:
    """Get how many monitors an employee has. employee_id is mandatory."""
    with connect() as db:
        row = find_employee(db, employee_id)
    if row is None:
        return not_found(employee_id)
    return {"employee_id": employee_id, "employee_name": row["employee_name"],
            "count_of_monitors": row["count_of_monitors"]}


@mcp.tool()
def order_laptop(employee_id: int) -> dict:
    """Submit a request to order a laptop for an employee. employee_id is mandatory."""
    return submit_order(employee_id, "laptop")


@mcp.tool()
def order_monitor(employee_id: int) -> dict:
    """Submit a request to order a monitor for an employee. employee_id is mandatory."""
    return submit_order(employee_id, "monitor")


init_db()

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0",
            port=int(os.getenv("PORT", "8080")),
            stateless_http=True, json_response=True)
