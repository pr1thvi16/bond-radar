# BondRadar

Checks a job offer letter for clauses worth questioning before you sign: service bonds, notice periods,
non-competes, original-document demands, variable pay and more. Not legal advice.

## Run (Python 3.9+, no packages)
    python app.py        # http://127.0.0.1:8001

## Add the LLM
By default it calls a local [Ollama](https://ollama.com) model, so the letter stays on your computer:

    ollama pull llama3.2
    python app.py

To use another OpenAI-compatible provider, set LLM_BASE_URL, LLM_MODEL and LLM_API_KEY.
The letter is then sent to that provider. Remove personal details first.

Without a working model the app runs a keyword check and says so.

## How it works
1. The letter is split into small parts and sent to the model, which returns JSON.
2. Any finding whose quote is not in the letter is removed.
3. Keyword rules run as a safety net, and findings are merged.
4. Each finding gets a fixed question to ask HR.

## Limitations
- A verified quote proves the sentence exists, not that the model's explanation is right.
- Keyword rules can flag harmless sentences and miss unusual wording.
- Text only: no PDF or scanned letters.
- Tested with a fictional letter and simulated model replies, not yet evaluated on a real model.
- English only.

## Test
    python -m unittest discover -s tests
