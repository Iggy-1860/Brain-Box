"""Send a question to any OpenAI-compatible LLM API and return a short spoken answer.

The provider is chosen in .env with LLM_BASE_URL, LLM_API_KEY and LLM_MODEL.
"""

import os
from typing import Dict, List, Tuple

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL = os.environ["LLM_MODEL"]
INSTRUCTIONS = (
    "You are a voice assistant answering through Alexa. "
    "Reply in plain spoken English. Your answers should be very concise, no more than a couple of sentences at most. "
    "No markdown, no lists, no URLs or emoticons."
)

client = OpenAI(
    base_url=os.environ.get("LLM_BASE_URL") or None,
    api_key=os.environ["LLM_API_KEY"],
    timeout=7.0,
)

Message = Dict[str, str]


def ask(question: str, history: List[Message]) -> Tuple[str, List[Message]]:
    """Return the answer and the updated conversation history.

    The history holds the earlier questions and answers of the session,
    so follow-up questions keep their context.
    """
    messages = [{"role": "system", "content": INSTRUCTIONS}, *history, {"role": "user", "content": question}]
    response = client.chat.completions.create(model=MODEL, messages=messages)
    answer = response.choices[0].message.content
    return answer, [*history, {"role": "user", "content": question}, {"role": "assistant", "content": answer}]
