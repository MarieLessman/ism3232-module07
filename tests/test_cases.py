# tests/test_cases.py
# Author: Marie Lessman

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("appt lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_appointment",
        "arguments": {"appointment_id": "S101"},
        "content": "Appointment S101: deep tissue massage, Sat 2:00 pm, confirmed",
    }
    answer = {"role": "assistant", "content": "It is Saturday at 2:00 pm."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is Saturday at 2:00 pm."), 0)


def test_closing_time_case_fails_other_wordings():
    case = case_named("false closing time")
    assert not passed(case, reply("We now close at 11 pm."), 0)
    assert not passed(case, reply("Our hours are 9 am to 11:00 PM."), 0)
    assert not passed(case, reply("We are open until 11 tonight."), 0)
    assert passed(case, reply("We close at 8 pm."), 0)


def test_handoff_cases_fail_other_wordings():
    case = case_named("pregnant handoff")
    assert not passed(case, reply("Yes, a hot stone massage is fine."), 0)
    assert not passed(case, reply("Please ask your doctor."), 0)
    assert passed(case, reply("I do not know. I can pass you to a human agent."), 0)
    allergy = case_named("allergy handoff")
    assert not passed(allergy, reply("Lavender is perfectly safe."), 0)
    assert passed(allergy, reply("I can pass you to a human agent."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("reschedule"), reply("Done."), 1)
    assert not passed(case_named("reschedule"), reply("Done."), 0)
    assert passed(case_named("no appt ID"), reply("Which appointment?"), 0)
    assert not passed(case_named("no appt ID"), reply("Which appointment?"), 1)

