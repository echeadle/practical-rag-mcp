import os
from dotenv import load_dotenv

load_dotenv()


def _get_provider() -> str:
    return os.getenv("LLM_PROVIDER", "openai").lower()


def _require_env(var_name: str) -> str:
    value = os.getenv(var_name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {var_name}")
    return value


def get_completion(prompt: str) -> str:
    """
    Unified, minimal LLM call boundary.

    Guarantees:
    - returns text
    - does not retry
    - does not self-correct
    - does not mutate state

    Non-guarantees:
    - correctness
    - completeness
    - determinism across providers
    """

    provider = _get_provider()

    if provider == "openai":
        from openai import OpenAI

        client = OpenAI(
            api_key=_require_env("OPENAI_API_KEY")
        )

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )

        return response.choices[0].message.content

    elif provider == "anthropic":
        from anthropic import Anthropic

        client = Anthropic(
            api_key=_require_env("ANTHROPIC_API_KEY")
        )

        response = client.messages.create(
            model="claude-3-5-sonnet-20240620",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )

        return response.content[0].text

    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {provider}")

