# Academic Platform

A proof of concept for academic assessments, with a FastAPI and MongoDB backend and a React/Vite frontend.

## Run locally

Start MongoDB locally, then open a terminal in this folder:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    export ACADEMIC_JWT_SECRET="$(openssl rand -hex 32)"
    export ACADEMIC_STAFF_INIT_KEY="$(openssl rand -hex 32)"
    uvicorn app.main:app --host 127.0.0.1 --port 8010

The API docs are at http://127.0.0.1:8010/docs. MongoDB defaults are documented in `.env.example`; export values in the shell if using a different instance. Keep the same JWT secret across restarts if you want existing sessions to remain valid.

In a separate terminal:

    cd 'bright-spark-route-main copy'
    npm ci
    VITE_API_BASE_URL=http://127.0.0.1:8010 npm run dev -- --host 127.0.0.1

If you want local demo accounts, set `ACADEMIC_SEED_DEMO=1` and set distinct `ACADEMIC_DEMO_STAFF_PASSWORD` and `ACADEMIC_DEMO_STUDENT_PASSWORD` values before starting the backend. Use a throwaway local database. Without a staff-init key, staff registration is disabled.

Supply fresh provider keys only if you need the optional provider integrations. Keep keys in local environment variables, not in frontend code or Git.

## About this copy

This is a source-only snapshot of the cleaned master branch. It has no Git objects or history. Tracked local environment files, databases, student CSVs, bundled environments, editor state and build caches were excluded. The release copy also removes hard-coded authentication defaults and uses synthetic demo identities. This is not a production deployment.
