"""Send a question to the OpenAI Responses API and return a short spoken answer."""

import os
from typing import Optional, Tuple

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL = os.environ.get("OPENAI_MODEL", "gpt-5.4-mini")
INSTRUCTIONS = (
    "You are a voice assistant answering through Alexa. "
    "Reply in plain spoken English. Your answers should be very concise, no more than a couple of sentences at most. "
    "No markdown, no lists, no URLs or emoticons."
)

client = OpenAI(timeout=7.0)


def ask(question: str, previous_response_id: Optional[str] = None) -> Tuple[str, str]:
    """Return the answer and its response id.

    Passing the id of the previous response continues that conversation,
    so OpenAI keeps the context of earlier questions.
    """
    response = client.responses.create(
        model=MODEL,
        instructions=INSTRUCTIONS,
        input=question,
        previous_response_id=previous_response_id,
        max_output_tokens=300,
    )
    return response.output_text, response.id
