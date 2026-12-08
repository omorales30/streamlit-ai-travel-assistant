import json

import pytest

from src.assistant import demo_answer, validate_conversation


def test_demo_is_simulated_without_network():
    assert "SIMULATED" in demo_answer("travel", "en")
    assert "SIMULADA" in demo_answer("viaje", "es")


def test_conversation_roundtrip():
    messages = [
        {"role": "user", "content": "hello"},
        {"role": "assistant", "content": "hi"},
    ]
    assert validate_conversation(json.dumps(messages).encode()) == messages


@pytest.mark.parametrize(
    "data", [b"", b"x", b"{}", b'[{"role":"system","content":"x"}]', b"x" * 200001]
)
def test_rejects_invalid_conversations(data):
    with pytest.raises(ValueError):
        validate_conversation(data)


def test_openai_adapter_streams_and_reports_usage(monkeypatch):
    from types import SimpleNamespace

    import openai

    from src.assistant import provider_stream

    observed = {}

    class Client:
        def __init__(self, **kwargs):
            observed["client"] = kwargs
            self.responses = self

        def create(self, **kwargs):
            observed["request"] = kwargs
            return iter(
                [
                    SimpleNamespace(type="response.output_text.delta", delta="hello"),
                    SimpleNamespace(
                        type="response.completed",
                        response=SimpleNamespace(
                            usage=SimpleNamespace(input_tokens=12, output_tokens=3)
                        ),
                    ),
                ]
            )

    monkeypatch.setattr(openai, "OpenAI", Client)
    usage = {}
    assert (
        "".join(
            provider_stream(
                "OpenAI",
                "test-model",
                "dummy",
                [{"role": "user", "content": "hi"}],
                usage,
            )
        )
        == "hello"
    )
    assert usage == {"input": 12, "output": 3}
    assert observed["request"]["stream"] is True
    assert observed["request"]["store"] is False
    assert observed["client"]["max_retries"] == 0


def test_gemini_adapter_streams_with_mock(monkeypatch):
    from types import SimpleNamespace

    from google import genai

    from src.assistant import provider_stream

    class Client:
        def __init__(self, **kwargs):
            self.models = self

        def generate_content_stream(self, **kwargs):
            return iter(
                [
                    SimpleNamespace(
                        text="hello",
                        usage_metadata=SimpleNamespace(
                            prompt_token_count=4, candidates_token_count=2
                        ),
                    )
                ]
            )

    monkeypatch.setattr(genai, "Client", Client)
    usage = {}
    assert (
        "".join(
            provider_stream(
                "Gemini",
                "test-model",
                "dummy",
                [{"role": "user", "content": "hi"}],
                usage,
            )
        )
        == "hello"
    )
    assert usage == {"input": 4, "output": 2}


def test_claude_adapter_streams_with_mock(monkeypatch):
    from types import SimpleNamespace

    import anthropic

    from src.assistant import provider_stream

    class Stream:
        text_stream = ("hello",)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def get_final_message(self):
            return SimpleNamespace(
                usage=SimpleNamespace(input_tokens=9, output_tokens=2)
            )

    class Client:
        def __init__(self, **kwargs):
            self.messages = self

        def stream(self, **kwargs):
            return Stream()

    monkeypatch.setattr(anthropic, "Anthropic", Client)
    usage = {}
    assert (
        "".join(
            provider_stream(
                "Claude",
                "test-model",
                "dummy",
                [{"role": "user", "content": "hi"}],
                usage,
            )
        )
        == "hello"
    )
    assert usage == {"input": 9, "output": 2}
