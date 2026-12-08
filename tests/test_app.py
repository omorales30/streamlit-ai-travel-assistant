from streamlit.testing.v1 import AppTest


def test_demo_starts_without_credentials_and_replies():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    assert not app.exception
    assert len(app.chat_input) == 1
    app.chat_input[0].set_value("Plan a trip").run(timeout=30)
    assert not app.exception
    assert len(app.chat_message) == 2
    assert "SIMULATED" in app.chat_message[1].markdown[0].value


def test_conversation_is_isolated_between_sessions():
    first = AppTest.from_file("../app.py", default_timeout=30).run()
    first.chat_input[0].set_value("Plan a trip").run(timeout=30)
    second = AppTest.from_file("../app.py", default_timeout=30).run()
    assert len(first.chat_message) == 2
    assert len(second.chat_message) == 0


def test_spanish_interface_and_budget_planner():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.sidebar.selectbox[0].select("Español").run()
    assert not app.exception
    assert "Asistente" in app.title[0].value
    assert any("presupuesto" in exp.label.lower() for exp in app.sidebar.expander)


def test_provider_error_does_not_display_secret(monkeypatch):
    from src import assistant

    def broken(*args, **kwargs):
        raise RuntimeError("dummy private detail")
        yield

    monkeypatch.setattr(assistant, "provider_stream", broken)
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.sidebar.selectbox[1].select("OpenAI").run()
    app.sidebar.text_input[0].set_value("dummy private detail")
    app.sidebar.text_input[1].set_value("model")
    app.chat_input[0].set_value("Plan a trip").run(timeout=30)
    assert not app.exception
    assert app.error and "dummy private detail" not in app.error[0].value


def test_demo_response_uses_manually_selected_language():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.sidebar.selectbox[0].select("Español").run()
    app.chat_input[0].set_value("A trip").run(timeout=30)
    assert "DEMOSTRACIÓN SIMULADA" in app.chat_message[1].markdown[0].value
    app.sidebar.selectbox[0].select("Português").run()
    app.chat_input[0].set_value("A trip").run(timeout=30)
    assert "DEMONSTRAÇÃO SIMULADA" in app.chat_message[-1].markdown[0].value
