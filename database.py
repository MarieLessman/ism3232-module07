# database.py
# Author: Marie Lessman

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_appointment(db_file, appointment_id):
    """Return one appointment, or None if there is no appointment with exactly this ID."""
    return query_one(
        db_file,
        "SELECT * FROM appointments WHERE appointment_id = ?",
        (appointment_id,),
    )


def find_service(db_file, name):
    """Return one service by exact name, or None."""
    return query_one(db_file, "SELECT * FROM services WHERE name = ?", (name,))


def service_names(db_file):
    """Return every service name in lower case, for finding a name inside a sentence."""
    rows = query_all(db_file, "SELECT name FROM services")
    return [row["name"].lower() for row in rows]


def add_change_request(db_file, appointment_id, new_value):
    """File a change request for staff and return its number."""
    return change(
        db_file,
        "INSERT INTO change_requests (appointment_id, new_value) VALUES (?, ?)",
        (appointment_id, new_value),
    )


def find_request(db_file, number):
    """Return one change request, or None if there is no request with this number."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return every change request still waiting for staff."""
    return query_all(db_file, "SELECT * FROM change_requests WHERE status = 'waiting'")


def approve_request(db_file, number):
    """Change the appointment's time once, then mark the request approved."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE appointments SET appointment_time = ? WHERE appointment_id = ?",
        (request["new_value"], request["appointment_id"]),
    )
    change(
        db_file,
        "UPDATE change_requests SET status = 'approved' WHERE number = ?",
        (number,),
    )
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Mark the request rejected. The appointment does not change."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )
    return f"Request {number} rejected."


def all_appointments(db_file):
    """Return every appointment, for main.py."""
    return query_all(db_file, "SELECT * FROM appointments")


def status_report(db_file):
    """Return how many appointments have each status."""
    sql = (
        "SELECT status, COUNT(*) AS appointments "
        "FROM appointments GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def set_appointment_status(db_file, appointment_id, status):
    """Set the status of one appointment."""
    change(
        db_file,
        "UPDATE appointments SET status = ? WHERE appointment_id = ?",
        (status, appointment_id),
    )


def service_choices(db_file):
    """Return every service name, for a dropdown."""
    rows = query_all(db_file, "SELECT name FROM services ORDER BY name")
    return [row[0] for row in rows]


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS services")
    conn.execute("DROP TABLE IF EXISTS appointments")
    conn.commit()
    conn.close()
    create_tables(db_file)

