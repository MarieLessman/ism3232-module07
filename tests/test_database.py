import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_appointments(db_file)) == 6
    assert len(database.query_all(db_file, "SELECT * FROM services")) == 6


def test_find_appointment_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_appointment(db_file, "S100")["guest"] == "Maddie Bishop"
    assert database.find_appointment(db_file, "S10") is None
    assert database.find_appointment(db_file, "s100") is None


def test_sql_in_an_appointment_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_appointment(db_file, "S100' OR '1'='1") is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    first = database.add_change_request(db_file, "S101", "Sat 1:00 pm")
    second = database.add_change_request(db_file, "S102", "Mon 9:00 am")
    assert first == 1
    assert second == 2
    assert database.find_request(db_file, 1)["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 2


def test_approve_changes_the_time_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "S101", "Sat 1:00 pm")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert (
        database.find_appointment(db_file, "S101")["appointment_time"] == "Sat 1:00 pm"
    )
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "S102", "Mon 9:00 am")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert (
        database.find_appointment(db_file, "S102")["appointment_time"] == "Sun 1:00 pm"
    )
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert (
        database.find_appointment(db_file, "S102")["appointment_time"] == "Sun 1:00 pm"
    )
    assert database.waiting_requests(db_file) == []


def test_status_report_counts_appointments(tmp_path):
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"status": "cancelled", "appointments": 1},
        {"status": "confirmed", "appointments": 5},
    ]


def test_set_appointment_status(tmp_path):
    db_file = make_db(tmp_path)
    database.set_appointment_status(db_file, "S100", "cancelled")
    assert database.find_appointment(db_file, "S100")["status"] == "cancelled"


def test_set_appointment_status_leaves_other_rows_alone(tmp_path):
    db_file = make_db(tmp_path)
    database.set_appointment_status(db_file, "S100", "cancelled")
    assert database.find_appointment(db_file, "S101")["status"] == "confirmed"
