# AI Multilingual Travel Assistant

Explore a simulated travel assistant in English, Spanish and Portuguese, with an illustrative budget planner and session-only conversation history. Optional OpenAI, Gemini and Claude adapters stream responses using a key supplied by the visitor.

**Educational prototype. Not deployed.**

![Actual local demonstration with synthetic data](assets/demo.png)

## Architecture and learning

Streamlit provides the interface and session state, `src/` contains validation and application logic, and `tests/` contains unit and AppTest checks. See [the educational guide](docs/LEARNING.md) for the model or provider flow, limitations and an exercise.

## Local setup

Use Python 3.12 in a new virtual environment. Install `python -m pip install -r requirements-dev.txt` and run `python -m streamlit run app.py` from this folder. Run `python -m pytest -q tests` for checks. Direct versions are pinned; the Windows/Python 3.12 transitive snapshot lacks hashes and the clean Linux installation was verified. Do not treat it as a cross-platform lock.

## Example

Choose the interface language → select Demo — simulated → ask for a fictional three-day itinerary → open the illustrative budget planner. Demo answers follow the selected language.

## Privacy and limitations

The default demo does not call an AI service. Selecting a provider sends the conversation to that provider, whose privacy and retention policies apply. Never enter private information. Token costs are estimates based on user-entered rates. No real API calls have been verified.

## Validation and provenance

Local Windows/Python 3.12 results on 8 December 2026: 15 passed; core 90%, complete code 85%. Coverage is statement coverage; full-code coverage includes `app.py` and `src`. A separate clean Linux/Python 3.12 installation also passed 15 tests with 85% app and source coverage; GitHub Actions was not run. New code and synthetic examples were developed for this portfolio in December 2026. The owner confirmed rights to the original code and synthetic screenshots; dependencies keep their own licenses.

## Roadmap

Improve accessibility and translations.

Omar Morales — Paraguay.

Third-party dependency inventory / Inventario de dependencias: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
