# NEXORA AI, Phase 1
`fe/` React + TypeScript frontend, `be/` FastAPI backend.

    cp .env.example .env      # fill in both values
    docker compose up --build

App: http://localhost:5173. API docs: http://localhost:8000/docs.

Without Docker: `cd fe && npm install && npm run dev`.
Backend tests (disposable database): `cd be && alembic upgrade head && python -m pytest`.

Not built yet: shadcn/ui, Lucide, Recharts charts, Vitest, notifications, global search,
project creation, member invitations, login rate limiting.
