# tools.py
# Author: Marie Lessman

import database


class CalmHarborTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.look_up_appointment,
            self.check_service,
            self.request_reschedule,
            self.check_request,
        ]

    def look_up_appointment(self, appointment_id):
        """Look up the status and time of one appointment.

        Args:
            appointment_id: The appointment ID, like S100.
        """
        for word in appointment_id.upper().split():
            appointment = database.find_appointment(self.db_file, word.strip("?.!,"))
            if appointment is not None:
                return (
                    f"Appointment {appointment['appointment_id']} is "
                    f"{appointment['status']} for {appointment['appointment_time']}."
                )
        return "No appointment with that ID was found. Appointment IDs look like S100."

    def check_service(self, service):
        """Check the price, length, and open spots for one service.

        Args:
            service: The service name, like swedish massage.
        """
        for name in database.service_names(self.db_file):
            if name in service.lower():
                found = database.find_service(self.db_file, name)
                return (
                    f"The {name} is ${found['price']:.2f} for {found['minutes']} minutes, "
                    f"with {found['openings']} openings."
                )
        return "That service was not found."

    def request_reschedule(self, appointment_id, new_time):
        """Ask staff to change the time of one appointment. Staff must approve it.

        Args:
            appointment_id: The appointment ID, like S100.
                 new_time: The time exactly as the customer typed it, like Sunday at 4 pm.
        """
        appointment_id = appointment_id.upper()
        if database.find_appointment(self.db_file, appointment_id) is None:
            return (
                "No appointment with that ID was found. Appointment IDs look like S100."
            )
        number = database.add_change_request(self.db_file, appointment_id, new_time)
        return f"Request {number} was sent to staff. The appointment time has not changed yet."

    def check_request(self, number):
        """Check what staff decided about one time change request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        appointment_id = request["appointment_id"]
        if request["status"] == "waiting":
            return f"Request {number} for appointment {appointment_id} is waiting for staff."
        return f"Request {number} for appointment {appointment_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "look_up_appointment":
            appointment_id = self.clean(arguments, "appointment_id")
            if appointment_id == "":
                return "The appointment ID is missing. Ask the customer for it."
            if not self.customer_said(history, appointment_id):
                return (
                    "The customer has not given that appointment ID. Ask them for it."
                )
            return self.look_up_appointment(appointment_id)
        if name == "check_service":
            service = self.clean(arguments, "service")
            if service == "":
                return "The service is missing. Ask the customer which service."
            return self.check_service(service)
        if name == "request_reschedule":
            appointment_id = self.clean(arguments, "appointment_id")
            new_time = self.clean(arguments, "new_time")
            if appointment_id == "" or new_time == "":
                return "The appointment ID and the new time are both needed."
            if not self.customer_said(history, appointment_id):
                return (
                    "The customer has not given that appointment ID. Ask them for it."
                )
            if not self.customer_said(history, new_time):
                return "The customer has not given that time. Ask them for it."
            return self.request_reschedule(appointment_id, new_time)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False

