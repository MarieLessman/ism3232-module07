import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import CalmHarborTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Willow", "Be friendly.", CalmHarborTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_appointment", {"appointment_id": "S101"}),
            {"text": "Your appointment S101 is confirmed."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("When is appointment S101?")
    assert (
        bot.history[1]["content"] == "Appointment S101 is confirmed for Sat 11:00 am."
    )


def test_made_up_appointment_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_reschedule",
                {"appointment_id": "S102", "new_time": "Sunday at 4 pm"},
            ),
            {"text": "What is your appointment ID?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please move my appointment to Friday at noon")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_keyword_model_still_answers_when_ollama_is_off(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)
    bot.respond("When is appointment S101?")
    assert (
        bot.history[1]["content"] == "Appointment S101 is confirmed for Sat 11:00 am."
    )
