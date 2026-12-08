# Travel assistants and privacy

Start in the simulated demo, ask for a sample itinerary, and explore the illustrative budget allocation. The answers are not live travel information. Confirm prices, safety, entry requirements and opening hours from official sources.

## Architecture

The Streamlit interface stores chat in session state. Local input validation precedes JSON import. Provider adapters optionally send user messages to OpenAI, Gemini or Claude, stream text and display usage when returned. API availability, provider retention and charges depend on the account and service.

## Exercise

Change one setting, predict what may change, rerun the demonstration, and record your observations. Do not infer real-world performance from synthetic data.
