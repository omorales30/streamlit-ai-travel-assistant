"""Local demo and explicitly selected provider adapters."""

import json

MAX_MESSAGES = 40
MAX_MESSAGE_LENGTH = 4000
MAX_JSON_BYTES = 200_000
SYSTEM = (
    "You are a travel planning assistant. Respond in the user's language. "
    "State that travel advice, prices, safety and entry rules may be outdated. "
    "Do not pretend to have checked current information."
)


def validate_conversation(raw: bytes) -> list[dict]:
    if not isinstance(raw, bytes) or not raw or len(raw) > MAX_JSON_BYTES:
        raise ValueError("Conversation must be a JSON file under 200 KB.")
    try:
        data = json.loads(raw.decode("utf-8-sig"))
    except (ValueError, UnicodeError) as exc:
        raise ValueError("Conversation must be valid UTF-8 JSON.") from exc
    if not isinstance(data, list) or len(data) > MAX_MESSAGES:
        raise ValueError("Conversation must be a list of at most 40 messages.")
    for i, item in enumerate(data):
        if not isinstance(item, dict) or set(item) != {"role", "content"}:
            raise ValueError("Each message must contain only role and content.")
        if item["role"] != ("user" if i % 2 == 0 else "assistant"):
            raise ValueError("Messages must alternate user and assistant roles.")
        if (
            not isinstance(item["content"], str)
            or not 0 < len(item["content"].strip()) <= MAX_MESSAGE_LENGTH
        ):
            raise ValueError("Each message must have bounded nonempty text.")
    if len(data) % 2:
        raise ValueError("Imported conversations must contain complete turns.")
    return data


def demo_answer(prompt: str, language: str) -> str:
    templates = {
        "en": "SIMULATED DEMO — Plan a flexible three-day trip: day 1 explore the historic center; day 2 visit a museum and local food market; day 3 choose a nature excursion. Budget separately for transport, lodging, meals and activities. Confirm opening hours, prices, entry rules and safety through official sources.",
        "es": "DEMOSTRACIÓN SIMULADA — Plan flexible de tres días: día 1 recorre el centro histórico; día 2 visita un museo y un mercado local; día 3 elige una excursión a la naturaleza. Separa el presupuesto de transporte, alojamiento, comidas y actividades. Verifica horarios, precios, requisitos de entrada y seguridad en fuentes oficiales.",
        "pt": "DEMONSTRAÇÃO SIMULADA — Plano flexível de três dias: dia 1 explore o centro histórico; dia 2 visite um museu e um mercado local; dia 3 escolha um passeio na natureza. Separe o orçamento para transporte, hospedagem, refeições e atividades. Confirme horários, preços, requisitos de entrada e segurança em fontes oficiais.",
    }
    return templates.get(language, templates["en"])


def provider_stream(provider, model, key, messages, usage):
    """Yield text; usage is populated only when the provider reports it."""
    if provider == "OpenAI":
        from openai import OpenAI

        client = OpenAI(api_key=key, timeout=30.0, max_retries=0)
        events = client.responses.create(
            model=model,
            instructions=SYSTEM,
            input=messages,
            max_output_tokens=600,
            stream=True,
            store=False,
        )
        for event in events:
            if event.type == "response.output_text.delta":
                yield event.delta
            elif event.type == "response.completed" and event.response.usage:
                usage.update(
                    input=event.response.usage.input_tokens,
                    output=event.response.usage.output_tokens,
                )
            elif event.type in {"response.failed", "error"}:
                raise RuntimeError("Provider request failed.")
    elif provider == "Gemini":
        from google import genai
        from google.genai import types

        client = genai.Client(
            api_key=key, http_options=types.HttpOptions(timeout=30000)
        )
        content = [
            types.Content(
                role="model" if m["role"] == "assistant" else "user",
                parts=[types.Part.from_text(text=m["content"])],
            )
            for m in messages
        ]
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM, max_output_tokens=600
        )
        for chunk in client.models.generate_content_stream(
            model=model, contents=content, config=config
        ):
            if chunk.text:
                yield chunk.text
            meta = chunk.usage_metadata
            if (
                meta
                and meta.prompt_token_count is not None
                and meta.candidates_token_count is not None
            ):
                usage.update(
                    input=meta.prompt_token_count, output=meta.candidates_token_count
                )
    elif provider == "Claude":
        from anthropic import Anthropic

        client = Anthropic(api_key=key, timeout=30.0, max_retries=0)
        with client.messages.stream(
            model=model, system=SYSTEM, messages=messages, max_tokens=600
        ) as stream:
            yield from stream.text_stream
            meta = stream.get_final_message().usage
            usage.update(input=meta.input_tokens, output=meta.output_tokens)
    else:
        raise ValueError("Unsupported provider")
