# Development Guide

## Local Development Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 16+
- Redis 7+
- Docker (optional, for services)

### Backend Development

#### 1. Setup Virtual Environment

```bash
cd services/api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### 2. Configure Environment

Create `.env` file:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/woundwatch
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=dev-secret-key
```

#### 3. Run Database Migrations

```bash
# Create tables (using SQLAlchemy)
python -c "from database import engine, Base; from models import *; Base.metadata.create_all(engine)"
```

#### 4. Run API Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development

#### 1. Install Dependencies

```bash
cd apps/clinician-web
npm install
```

#### 2. Run Development Server

```bash
npm run dev
```

Access at http://localhost:5173

### AI Inference Service

#### 1. Setup

```bash
cd services/inference
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### 2. Run Service

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

### Worker Service

#### 1. Setup

```bash
cd services/worker
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### 2. Run Worker

```bash
celery -A worker.celery_app worker --loglevel=info
```

## Project Structure

```
woundwatch/
├── apps/
│   ├── clinician-web/      # React dashboard
│   └── landing/            # Landing page
├── services/
│   ├── api/                # FastAPI backend
│   │   ├── main.py         # Application entry
│   │   ├── models.py       # Database models
│   │   ├── schemas.py      # Pydantic schemas
│   │   ├── auth.py         # Authentication
│   │   ├── storage.py      # S3 utilities
│   │   └── config.py       # Configuration
│   ├── inference/          # AI service
│   │   ├── main.py         # FastAPI app
│   │   ├── inference_engine.py  # CV analysis
│   │   └── config.py
│   └── worker/             # Celery worker
│       ├── worker.py       # Task definitions
│       └── config.py
└── infra/
    └── docker-compose.yml  # Full stack
```

## Code Style

### Python

- Follow PEP 8
- Use type hints
- Maximum line length: 100
- Use Black formatter (optional)

### JavaScript/React

- Use ESLint
- Follow Airbnb style guide
- Use functional components with hooks
- Prefer named exports

## Testing

### Backend Tests

```bash
cd services/api
pytest
```

### Frontend Tests

```bash
cd apps/clinician-web
npm test
```

## Database Migrations

Using Alembic (when set up):

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Debugging

### API Debugging

- Use FastAPI's interactive docs: http://localhost:8000/docs
- Enable debug logging in `main.py`
- Use Python debugger: `import pdb; pdb.set_trace()`

### Frontend Debugging

- Use React DevTools browser extension
- Check browser console for errors
- Use Vite's HMR for hot reloading

### Database Debugging

```bash
# Connect to database
docker-compose exec db psql -U postgres woundwatch

# View tables
\dt

# Query data
SELECT * FROM episodes;
```

## Common Issues

### Port Already in Use

```bash
# Find process using port
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill process
kill -9 <PID>
```

### Database Connection Errors

- Verify PostgreSQL is running
- Check DATABASE_URL format
- Ensure database exists

### CORS Errors

- Verify CORS settings in `main.py`
- Check frontend API_URL configuration

## Git Workflow

1. Create feature branch: `git checkout -b feature/name`
2. Make changes and commit
3. Push and create pull request
4. Code review and merge

## Dependencies

### Adding Python Dependencies

```bash
pip install package-name
pip freeze > requirements.txt
```

### Adding Node Dependencies

```bash
npm install package-name
# package.json updated automatically
```
