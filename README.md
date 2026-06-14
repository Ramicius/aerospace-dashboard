# Aerospace Testing Dashboard

Monorepo for the aerospace testing dashboard — Next.js frontend and FastAPI backend.

## Project structure

```
aerospace/
├── frontend/          # Next.js app
├── backend/           # FastAPI API + Alembic migrations
├── docker-compose.yml # Local development stack
└── .github/workflows/ # CI/CD (frontend + backend jobs)
```

## Local setup

### Prerequisites

- Node.js 18+
- Python 3.10+
- Docker & Docker Compose (optional)
- PostgreSQL (or use Docker Compose)

### Frontend

```bash
cd frontend
cp .env.example .env
cp firebase_config.example.ts firebase_config.ts   # fill in your Firebase web config
npm install
npm run dev
```

### Backend

```bash
cd backend
cp .env.example .env
# Place your Firebase service account JSON at the path set in FIREBASE_CREDENTIALS
pip install -r requirements.txt
alembic upgrade head    # run database migrations
uvicorn app.main:app --reload --port 8000
```

### Docker Compose (all services)

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
# Add backend/firebase_credentials.json before starting
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API health: http://localhost:8000/health

## Database migrations

Migrations are managed with Alembic. The container entrypoint runs `alembic upgrade head` automatically on startup.

```bash
cd backend
alembic upgrade head          # apply migrations
alembic revision --autogenerate -m "describe change"  # create new migration
```

If your database already has tables (from the old `create_all` approach), stamp the current version instead of re-creating tables:

```bash
alembic stamp head
```

## Environment variables

| Service  | File | Variables |
|----------|------|-----------|
| Frontend | `frontend/.env.example` | `NEXT_PUBLIC_API_URL` |
| Frontend | `frontend/firebase_config.example.ts` | Firebase web SDK config (copy to `firebase_config.ts`) |
| Backend  | `backend/.env.example` | `DATABASE_URL`, `FIREBASE_CREDENTIALS`, `FIREBASE_CREDENTIALS_JSON`, `CORS_ORIGINS`, `AWS_REGION`, `S3_BUCKET_NAME`, `SQL_ECHO` |

## GitHub Actions secrets

| Secret | Used by |
|--------|---------|
| `AWS_ACCOUNT_ID` | Both jobs |
| `ECR_REPO_FRONTEND` | Frontend ECR push |
| `ECR_REPO_BACKEND` | Backend ECR push |
| `ECS_CLUSTER_NAME` | Both ECS deploys |
| `ECS_SERVICE_FRONTEND` | Frontend ECS deploy |
| `ECS_SERVICE_BACKEND` | Backend ECS deploy |
| `FIREBASE_CONFIG` | Frontend Firebase web config (JSON) |
| `NEXT_PUBLIC_API_URL` | Frontend build, Docker, backend health check |
| `DATABASE_URL` | Backend ECS task (set in task definition) |
| `FIREBASE_CREDENTIALS` or `FIREBASE_CREDENTIALS_JSON` | Backend ECS task |
| `CORS_ORIGINS` | Backend ECS task |

Configure backend environment variables in your **ECS task definition** (or AWS Secrets Manager). The deploy workflow only pushes the image and triggers a rolling update.

## CI/CD

On pull requests: lint, build, and validate both services.

On push to `main`: build Docker images (tagged with commit SHA + `latest`) and deploy both frontend and backend to ECS.

Jobs only run when their respective paths change.

## Monorepo migration

This project was consolidated from two separate repos:

- `Aerospace-Testing-Dashboard-UI` (frontend)
- `Aerospace-Testing-Dashboard` (backend)

To use the monorepo:

1. Create a new GitHub repo (or repurpose one of the existing repos)
2. Push the `aerospace/` root directory as the repo root
3. Copy all GitHub secrets from both old repos into the new repo
4. Add the new secrets: `ECR_REPO_BACKEND`, `ECS_SERVICE_BACKEND`
5. Create an ECS service for the backend (same cluster as frontend)
6. Set backend env vars in the ECS task definition
7. Archive or redirect the old repos
