# Arrakis Pulse AI
Desert resource and survival intelligence prototype. All data is simulated.

## Structure
- `src/` frontend (React, Vite, Tailwind, Recharts)
- `api/` backend (FastAPI)
- `ml/` AI/ML: Ridge demand forecast, logistic regression storm risk, Isolation Forest anomaly detection

## Run locally (two terminals)
    pip install -r requirements.txt uvicorn
    uvicorn api.index:app --port 8000

    npm install
    npm run dev

## Deploy
1. Push this folder's contents to a GitHub repository.
2. In Vercel: Add New > Project > import the repo > Deploy. No environment variables needed.

## Limits
Models are trained on synthetic data at startup, so results show the workflow, not real-world accuracy.
There is no database; recommendations are rule-based.
