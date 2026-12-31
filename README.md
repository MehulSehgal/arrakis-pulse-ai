# Arrakis Pulse AI

Desert resource and survival intelligence prototype. All data is simulated.

## Run locally

Build the frontend and install the Python dependencies:

```bash
npm ci
npm run build
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt uvicorn
uvicorn main:app --reload
```

Open <http://127.0.0.1:8000>. The FastAPI app serves both the frontend and the
`/api/dashboard` endpoint.

## Deploy to Vercel

Import this repository as a Vercel project and keep the project root at the
repository root. The included configuration selects Vercel's FastAPI framework
preset, pins Python 3.12, and builds the Vite frontend using the root
`package-lock.json`. Python dependencies are declared in `pyproject.toml` for
Vercel and mirrored in `requirements.txt` for local pip installs. No environment
variables are required.

After deployment, open the site and check `/api/dashboard` for the dashboard
JSON response.

## Limits

Models are trained on synthetic data at startup, so results show the workflow,
not real-world accuracy. There is no database; recommendations are rule-based.
