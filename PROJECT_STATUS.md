# IronPulse Project Status

**Last verified:** 2026-10-28
**Runtime:** Windows, Python 3.14.7
**Current stage:** Stage 2 - COMPLETE

## Stage 1 - Foundation, Authentication, and Database

Stage 1 behavior is preserved. Its 41 original authentication and profile tests
continue to pass as part of the full suite.

## Stage 2 - Workout Engine, Nutrition, and Gamification

**Status: COMPLETE - verified by automated tests**

| Requirement | Status |
|---|---|
| Seeded exercise, food, and achievement catalogs | PASS |
| Catalog seeding is repeatable and does not replace existing entries | PASS |
| Profile-, goal-, skill-, equipment-, and duration-based workout generation | PASS |
| Persisted prescriptions separated from actual exercise performance | PASS |
| Input validation and backend owner checks for workouts and food logs | PASS |
| Duplicate workout, exercise log, food log, XP, streak, and achievement prevention | PASS |
| Persisted XP transactions, levels, achievements, and game-energy HP | PASS |
| Timezone-aware daily workout streaks and idempotent activity records | PASS |
| Nutrition targets, preference/allergy-filtered catalog suggestions, food logging | PASS |
| Real, user-scoped workout and food progress aggregations/charts | PASS |
| Alembic upgrade preserves pre-existing user and profile data | PASS |
| Stage 2 tests | PASS |

### Verified Test Results

- Full test suite: **55 passed, 1 pre-existing SQLAlchemy deprecation warning, 0 failed**
- Includes the 41 Stage 1 tests and focused Stage 2 service, validation,
  idempotency, ownership, timezone, persistence, and migration tests.
- Python compilation check passed for app, models, services, pages, migrations,
  and tests.
- Alembic migration chain upgrades a database with an existing user and profile
  to the current head while preserving both records.
- SQLite startup adopts verified unversioned Stage 1 or complete pre-Alembic
  Stage 2 schemas, then migrates without removing user or profile records.

Food/macronutrient values, calorie burn, and suggested daily targets are estimates.
The starter catalog only provides allergy metadata for its listed common allergens;
the recommendation service excludes entries without complete metadata and refuses
unsupported allergy filters. It is not medical or dietetic advice.

## Stage 3 and Stage 4

**Not started or claimed complete.** The workspace and committed project roadmap
describe Stage 2 and mention OpenAI/AI Coach in general terms, but do not include
the original Stage 3 and Stage 4 requirements or acceptance criteria. These stages
remain blocked pending the original specification; no scope has been invented.

## Running the Application

```powershell
pip install -r requirements.txt
streamlit run app.py
```

See [README.md](README.md) for setup, migrations, tests, and operational notes.
