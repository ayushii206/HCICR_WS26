
"""Custom actions for the H-BRS MAS Admission Assistant."""

from typing import Any, Dict, List, Text

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import EventType, SlotSet


class ActionApplicationChecklist(Action):
    """Generate a country-specific MAS application checklist."""

    def name(self) -> Text:
        """Return the name registered in the Rasa domain."""
        return "action_application_checklist"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any]
    ) -> List[EventType]:
        """Generate a checklist based on the degree country."""

        # Retrieve the country collected by the Rasa form.
        country_input = tracker.get_slot("degree_country")
        country = str(country_input or "").strip().lower()

        # Standard application documents.
        checklist = [
            "Bachelor's degree certificate",
            "Academic transcripts",
            "Grading system information, if applicable",
            "Current CV",
            "Motivation letter (maximum 2 pages)",
            "Proof of English proficiency",
        ]

        # Additional country-specific guidance.
        if country == "india":
            country_name = "India"
            additional_info = (
                "Applicants with degrees from India should check "
                "whether an APS certificate is required for their "
                "application."
            )

        elif country == "china":
            country_name = "China"
            additional_info = (
                "Applicants with degrees from China should check "
                "the applicable APS verification requirements."
            )

        elif country == "vietnam":
            country_name = "Vietnam"
            additional_info = (
                "Applicants with degrees from Vietnam should "
                "check the applicable APS requirements."
            )

        elif country == "pakistan":
            country_name = "Pakistan"
            additional_info = (
                "Applicants with degrees from Pakistan should "
                "check whether HEC attestation is required."
            )

        elif country == "germany":
            country_name = "Germany"
            additional_info = (
                "For a degree obtained in Germany, check the "
                "H-BRS application portal and the relevant "
                "admission requirements."
            )

        else:
            country_name = country_input or "your country"
            additional_info = (
                "Additional verification documents, certified "
                "translations or specific application procedures "
                "may apply to your degree."
            )

        # Dynamically number the standard documents.
        numbered_list = "\n".join(
            f"{index}. {document}"
            for index, document in enumerate(checklist, start=1)
        )

        # Construct the personalized chatbot response.
        message = (
            f"MAS Application Checklist - {country_name}\n\n"
            "Standard documents:\n\n"
            f"{numbered_list}\n\n"
            "Additional guidance:\n"
            f"{additional_info}\n\n"
            "Please verify the exact requirements and "
            "application route on the official H-BRS website:\n"
            "https://www.h-brs.de/en/inf/"
            "admission-application-master-autonomous-systems"
        )

        # Send the generated response to the student.
        dispatcher.utter_message(text=message)

        # Reset the country so a new checklist request
        # can collect a different country.
        return [SlotSet("degree_country", None)]
