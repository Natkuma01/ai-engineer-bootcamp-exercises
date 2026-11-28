"""Everything that talks to the language model."""

import os

from dotenv import load_dotenv
from openai import OpenAI


def create_client():
    """Connect to Groq using the key saved in .env."""
    load_dotenv()
    return OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=os.environ["GROQ_API_KEY"],
    )


def build_system_prompt(settings):
    """Turn the persona settings into the system prompt."""
    assistant = settings["assistant"]
    persona = assistant["persona"]

    prompt = f"You are {assistant['name']}, {persona['role']}. "
    prompt += f"Your tone is {persona['tone']}.\n"
    prompt += "Always follow these rules:\n"
    for rule in persona["rules"]:
        prompt += f"- {rule}\n"
    return prompt


def build_messages(settings, history):
    """Put the system prompt in front of the most recent turns."""
    system_message = {"role": "system", "content": build_system_prompt(settings)}
    max_turns = settings["history"]["max_turns"]
    # The newest turn has no reply yet, so keep one message less than two per turn.
    recent_history = history[-(max_turns * 2 - 1):]
    return [system_message] + recent_history


def ask_model(client, settings, history):
    """Send the conversation to the model. Returns the reply and some stats."""
    try:
        messages = build_messages(settings, history)
        response = client.chat.completions.create(
            model=settings["model"]["name"],
            messages=messages,
            max_tokens=settings["model"].get("max_tokens", 200),
            temperature=settings["model"].get("temperature", 0.7),
            reasoning_effort="low",
        )
        return {
            "reply": response.choices[0].message.content,
            "messages_sent": len(messages),
            "tokens_in": response.usage.prompt_tokens,
            "tokens_out": response.usage.completion_tokens,
        }
    except Exception as error:
        # Show what went wrong, then let the chat keep going.
        print(f"\nError ({type(error).__name__}): {error}")
        return None
