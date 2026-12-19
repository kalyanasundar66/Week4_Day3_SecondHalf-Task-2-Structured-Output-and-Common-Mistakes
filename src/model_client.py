
import os

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
    timeout=120.0
)


def get_response(prompt, json_mode=False):
    """
    Send a prompt to Ollama and return the model response.

    json_mode=True requests a JSON object from the model.
    """

    messages = [
        {
            "role": "system",
            "content": (
                "You extract information accurately from resumes. "
                "Never invent candidate information."
            )
        },
        {
            "role": "user",
            "content": prompt
        }
    ]

    options = {}

    if json_mode:
        messages[0]["content"] += (
            " Return the answer as a JSON object only."
        )
        options["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0,
        **options
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("The model returned an empty response.")

    return content.strip()
