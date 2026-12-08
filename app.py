"""Session-only multilingual travel assistant."""

import json

import streamlit as st

from src.assistant import (
    MAX_MESSAGES,
    demo_answer,
    provider_stream,
    validate_conversation,
)
from src.locales import EXTRA, LABELS

st.set_page_config(
    page_title="AI Multilingual Travel Assistant", page_icon="🧭", layout="wide"
)
lang = st.sidebar.selectbox("Language / Idioma", ["English", "Español", "Português"])
t = LABELS[lang]
x = EXTRA[lang]
st.title(t[0])
st.warning(t[1])
st.caption("Omar Morales — Paraguay · Prototype 0.1.0")
st.info(x["privacy"])
provider = st.sidebar.selectbox(t[2], [t[10], "OpenAI", "Gemini", "Claude"])
key = ""
model = ""
if provider != t[10]:
    key = st.sidebar.text_input(t[3], type="password", max_chars=512)
    model = st.sidebar.text_input(t[4], max_chars=100, placeholder="Model ID")
    st.sidebar.caption(x["cost_notice"])
    input_rate = st.sidebar.number_input(x["input_rate"], min_value=0.0, value=None)
    output_rate = st.sidebar.number_input(x["output_rate"], min_value=0.0, value=None)
state = st.session_state
if "messages" not in state:
    state.messages = []
if st.sidebar.button(t[6]):
    state.messages = []
    st.rerun()
upload = st.sidebar.file_uploader(t[8], type="json", max_upload_size=1)
if upload and st.sidebar.button(t[8]):
    try:
        state.messages = validate_conversation(upload.getvalue())
        st.rerun()
    except ValueError:
        st.sidebar.error(x["invalid"])
st.sidebar.download_button(
    t[7],
    json.dumps(state.messages, ensure_ascii=False),
    "conversation.json",
    "application/json",
)
for message in state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
prompt = st.chat_input(t[5], max_chars=4000)
if prompt:
    if len(state.messages) >= MAX_MESSAGES:
        st.error(x["limit"])
    elif provider != t[10] and (not key.strip() or not model.strip()):
        st.error(x["key_required"])
    else:
        state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        usage = {}
        try:
            with st.chat_message("assistant"):
                if provider == t[10]:
                    response = demo_answer(prompt, {"English": "en", "Español": "es", "Português": "pt"}[lang])
                    st.write(response)
                else:
                    response = st.write_stream(
                        provider_stream(
                            provider, model.strip(), key, state.messages, usage
                        )
                    )
            if (
                not isinstance(response, str)
                or not response.strip()
                or len(response) > 4000
            ):
                raise ValueError("Invalid response")
            state.messages.append({"role": "assistant", "content": response})
            if usage:
                st.caption(x["tokens"].format(**usage))
                if input_rate is not None and output_rate is not None:
                    estimated = (
                        usage["input"] * input_rate + usage["output"] * output_rate
                    ) / 1_000_000
                    st.caption(x["estimated"].format(value=estimated))
        except Exception:  # noqa: BLE001 - provider exceptions may include sensitive request details
            state.messages.pop()
            st.error(t[9])

with st.sidebar.expander(x["budget"]):
    currency = st.selectbox("Currency / Moneda / Moeda", ["USD", "EUR", "PYG", "BRL"])
    budget = st.number_input(x["amount"], min_value=0.0, value=1000.0)
    days = st.number_input(x["days"], min_value=1, max_value=90, value=3)
    st.caption(x["breakdown"])
    for key_name, fraction in (
        ("lodging", 0.4),
        ("food", 0.25),
        ("transport", 0.2),
        ("activities", 0.15),
    ):
        st.write(f"{x[key_name]}: {currency} {budget * fraction:,.2f}")
    st.write(f"{x['daily']}: {currency} {budget / days:,.2f}")
with st.expander(x["learn"]):
    st.write(x["education"])
