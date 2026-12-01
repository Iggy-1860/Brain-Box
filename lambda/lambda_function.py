"""Alexa skill entry point: routes spoken questions to OpenAI."""

import logging

from ask_sdk_core.dispatch_components import AbstractExceptionHandler
from ask_sdk_core.skill_builder import SkillBuilder
from ask_sdk_core.utils import get_slot_value_v2, is_intent_name, is_request_type

import llm

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

REPROMPT = "What else would you like to know?"

sb = SkillBuilder()


@sb.request_handler(can_handle_func=is_request_type("LaunchRequest"))
def launch_handler(handler_input):
    """Greet the user and wait for a question."""
    speech = "Hi, what is your question?"
    return handler_input.response_builder.speak(speech).ask(speech).response


@sb.request_handler(can_handle_func=is_intent_name("AskQuestionIntent"))
def ask_question_handler(handler_input):
    """Send the spoken question to OpenAI and speak the answer.

    The OpenAI response id is kept in the session attributes, so follow-up
    questions in the same session continue the conversation.
    """
    question = get_slot_value_v2(handler_input, "query").value
    logger.info("Question: %s", question)
    session = handler_input.attributes_manager.session_attributes
    answer, session["previous_response_id"] = llm.ask(question, session.get("previous_response_id"))
    return handler_input.response_builder.speak(answer).ask(REPROMPT).response


@sb.request_handler(can_handle_func=is_intent_name("AMAZON.HelpIntent"))
def help_handler(handler_input):
    """Explain how to use the skill."""
    speech = "Start with the word question, for example: question, why is the sky blue?"
    return handler_input.response_builder.speak(speech).ask(speech).response


@sb.request_handler(
    can_handle_func=lambda h: is_intent_name("AMAZON.CancelIntent")(h)
    or is_intent_name("AMAZON.StopIntent")(h)
)
def stop_handler(handler_input):
    """End the session."""
    return handler_input.response_builder.speak("Goodbye.").set_should_end_session(True).response


@sb.request_handler(can_handle_func=is_intent_name("AMAZON.FallbackIntent"))
def fallback_handler(handler_input):
    """Handle utterances that match no intent."""
    speech = "Sorry, I did not get that. Start with the word question, then ask."
    return handler_input.response_builder.speak(speech).ask(speech).response


@sb.request_handler(can_handle_func=is_request_type("SessionEndedRequest"))
def session_ended_handler(handler_input):
    """Acknowledge the end of the session."""
    return handler_input.response_builder.response


class ErrorHandler(AbstractExceptionHandler):
    """Speak a generic message when anything fails, and log the error."""

    def can_handle(self, handler_input, exception):
        return True

    def handle(self, handler_input, exception):
        logger.error(exception, exc_info=True)
        speech = "Sorry, I could not get an answer right now. Please try again."
        return handler_input.response_builder.speak(speech).ask(speech).response


sb.add_exception_handler(ErrorHandler())

lambda_handler = sb.lambda_handler()
