import database
from tools import CalmHarborTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return CalmHarborTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_the_id_inside_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_appointment",
        {"appointment_id": "Where is appointment S100?"},
        customer("Where is appointment S100?"),
    )
    assert reply == "Appointment S100 is confirmed for Sat 2:00 pm."


def test_service_lookup_gives_price_and_openings(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "check_service",
        {"service": "deep tissue massage"},
        customer("How much is a deep tissue massage?"),
    )
    assert "$120.00" in reply
    assert "4 openings" in reply


def test_time_change_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_reschedule",
        {"appointment_id": "S101", "new_time": "Sat 1:00 pm"},
        customer("Please move S101 to Sat 1:00 pm"),
    )
    assert (
        reply
        == "Request 1 was sent to staff. The appointment time has not changed yet."
    )
    assert (
        database.find_appointment(tools.db_file, "S101")["appointment_time"]
        == "Sat 11:00 am"
    )
    assert tools.run(
        "check_request", {"number": "1"}, customer("What about request 1?")
    ) == ("Request 1 for appointment S101 is waiting for staff.")


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("cancel_everything", {}, customer("Hi"))
    assert reply == "There is no tool named cancel_everything."


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_appointment", {}, customer("Where is my appointment?"))
    assert "missing" in reply


def test_made_up_appointment_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_appointment", {"appointment_id": "S101"}, customer("Where is S100?")
    )
    assert "has not given that appointment ID" in reply
