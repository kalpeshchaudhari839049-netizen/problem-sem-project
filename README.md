# IronPulse

IronPulse is an AI-powered home fitness companion built with Python and Streamlit for
second-year Data Science students at RCPIT Shirpur.

## Features

- User registration and login with bcrypt password hashing
- Profile onboarding and fitness preferences
- Personalized, rule-based workout generation with an exercise catalog
- Active workout tracking, exercise logs, and completed-workout history
- Nutrition targets, food search, daily logging, and nutrition estimates
- Workout, nutrition, XP, HP, streak, and achievement tracking
- Plotly progress dashboards
- SQLite development and PostgreSQL production support
- Alembic schema migrations

## Verified Stage 2

The Stage 2 exercise, workout, nutrition, and gamification workflows are implemented.
The development catalog is seeded idempotently; workout plans and performance logs
are persisted separately; food, XP, achievement, and streak records are scoped to
the authenticated user. Request keys and database uniqueness constraints prevent
replayed log requests and duplicate rewards. Streak dates use the profile's IANA
timezone, and progress charts aggregate saved workout and food records.

Nutrition targets and calorie burn are estimates, and the starter food catalog is
limited. Food suggestions apply recorded dietary preferences and supported allergy
metadata; they are not medical or dietetic advice.

Validation on Python 3.14.7: `python -m pytest tests -q` — **55 passed**.
The migration test upgrades a database containing an existing user and profile
without deleting either record. Stage 3 and Stage 4 are not marked complete; their
full specifications were not present in the workspace or committed project roadmap.

## Technology

- Python 3.11+
- Streamlit
- SQLAlchemy 2
- Alembic
- SQLite / PostgreSQL
- bcrypt
- Plotly / Pandas
- OpenAI SDK (optional, backend integration)
- pytest

## Local Setup

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

Open `http://localhost:8501`.

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy database URL | SQLite development database |
| `SECRET_KEY` | Required production application secret | Development-only placeholder |
| `BCRYPT_ROUNDS` | bcrypt cost factor | `12` |
| `SESSION_TIMEOUT_HOURS` | Idle session timeout | `24` |
| `MAX_LOGIN_ATTEMPTS` | Failed attempts before lockout | `5` |
| `LOGIN_LOCKOUT_SECONDS` | Login lockout duration | `900` |
| `OPENAI_API_KEY` | Optional backend OpenAI key | Empty |
| `OPENAI_MODEL` | Optional OpenAI model | `gpt-4o-mini` |
| `APP_ENV` | `development` or `production` | `development` |
| `DEBUG` | SQL/debug mode | `True` |

Generate a secret with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Never commit `.env`, database credentials, or API keys.

## Database Setup

Development uses SQLite automatically. For PostgreSQL:

```bash
createdb ironpulse_db
# Set DATABASE_URL in .env
python -m alembic upgrade head
python -m alembic current
```

On SQLite, the app applies Alembic migrations during startup. Known unversioned
Stage 1 databases and structurally complete pre-Alembic Stage 2 databases are
adopted without dropping or recreating their tables. Incomplete or unknown schemas
stop with an explicit error for manual review; back up databases before upgrades.

Create or rollback migrations with:

```bash
python -m alembic revision --autogenerate -m "describe change"
python -m alembic upgrade head
python -m alembic downgrade -1
```

Before a production migration, back up the database and verify the migration plan.
Downgrade migrations can be destructive and must be reviewed before use.

## Testing

```bash
python -m pytest tests -v
```

The test suite covers authentication, profile isolation, workouts, nutrition,
gamification, idempotency, and database persistence.

## Backup and Recovery

SQLite:

```bash
copy ironpulse_dev.db backups\ironpulse_YYYYMMDD_HHMM.db
```

PostgreSQL:

```bash
pg_dump "$DATABASE_URL" > backups/ironpulse_YYYYMMDD.sql
psql "$DATABASE_URL" < backups/ironpulse_YYYYMMDD.sql
```

Verify backup files immediately, retain them outside the application host, and test
restores regularly. Never restore over live user data without a downtime plan.

## Deployment

1. Use HTTPS and a managed PostgreSQL database.
2. Set `APP_ENV=production`, `DEBUG=False`, a strong `SECRET_KEY`, and database credentials.
3. Keep `OPENAI_API_KEY` only in server-side environment secrets.
4. Run Alembic migrations before starting the application.
5. Start the app:
   `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`

Streamlit secrets and environment variables must not be written to frontend code.

## Security Notes

- Passwords are bcrypt-hashed and never stored in plaintext.
- Sensitive operations require an authenticated user and ownership checks.
- SQLAlchemy ORM/parameterized queries reduce SQL-injection risk.
- Login attempts are throttled in-process; production deployments with multiple
  processes should use shared Redis or a database-backed limiter.
- Session timeout is enforced from Streamlit session state.
- Password reset email delivery, an admin dashboard, and role-managed user controls
  are not yet implemented and remain production work.
- Review Git history for exposed credentials; removing a secret from the current
  commit does not revoke it. Rotate any exposed credential.
