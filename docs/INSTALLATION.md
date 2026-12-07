# Installation

## Requirements

- Python 3.12 (tested on 3.12.3)
- No Splunk instance required (integration runs in SIMULATED mode)

## Steps

```bash
git clone https://github.com/Akhil-DSec/enterpriseguard.git
cd enterpriseguard
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
pip install -r requirements.txt
python scripts/seed_data.py
streamlit run app.py
```

Open http://localhost:8501 in a browser.

## FastAPI (optional, separate terminal)

```bash
uvicorn api:app --port 8001
# http://localhost:8001/health
# http://localhost:8001/docs
```

## Tests

```bash
python -m pytest tests/ -v
```

## Splunk (optional, real trial only)

Set the environment variables, then use the **Splunk Integration** page in
the app and press **Test Splunk connection**. Full steps are in
`docs/SPLUNK_SETUP.md` (to be written after a real trial — see
LIMITATIONS.md) and `spl/README.md`. Never paste a HEC token into chat or
commit it to git.
