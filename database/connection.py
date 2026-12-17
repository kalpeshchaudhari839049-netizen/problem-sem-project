"""
Database connection management.
Provides engine creation, session factory, and health checks.
"""

import logging
from contextlib import contextmanager
from typing import Generator
from pathlib import Path

from sqlalchemy import create_engine, text, event, inspect
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import OperationalError

from config import settings

logger = logging.getLogger(__name__)

# Build engine with appropriate settings
_engine_kwargs = {
    "echo": settings.DEBUG and settings.is_development,
    "pool_pre_ping": True,  # Verify connections before use
}

if settings.using_sqlite:
    # SQLite-specific settings
    _engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    # PostgreSQL connection pool settings
    _engine_kwargs["pool_size"] = 5
    _engine_kwargs["max_overflow"] = 10
    _engine_kwargs["pool_timeout"] = 30

engine = create_engine(settings.DATABASE_URL, **_engine_kwargs)

# Enable foreign key enforcement for SQLite
if settings.using_sqlite:
    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_conn, connection_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

# Session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """
    Context manager that provides a database session.
    Automatically commits on success and rolls back on error.

    Usage:
        with get_db_session() as db:
            user = db.query(User).filter_by(id=1).first()
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def check_database_connection() -> tuple[bool, str]:
    """
    Tests whether the database is reachable.
    Returns (success: bool, message: str).
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "Database connection successful."
    except OperationalError as exc:
        logger.error("Database connection failed: %s", exc)
        return False, f"Database connection failed: {exc}"
    except Exception as exc:
        logger.error("Unexpected database error: %s", exc)
        return False, f"Unexpected error: {exc}"


def init_db() -> None:
    """
    Applies Alembic migrations for SQLite development databases.
    Existing unversioned Stage 1 or complete pre-Alembic Stage 2 schemas are
    adopted only after their tables and columns have been verified.
    """
    from alembic import command
    from alembic.config import Config

    config = Config(str(Path(__file__).parent.parent / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
    if settings.using_sqlite:
        _adopt_unversioned_sqlite_schema(config)
    command.upgrade(config, "head")
    logger.info("Database migrations applied (development mode).")


_STAGE1_COLUMNS = {
    "users": {
        "id", "email", "username", "password_hash", "is_active", "is_verified",
        "last_login", "created_at", "updated_at",
    },
    "user_profiles": {
        "id", "user_id", "display_name", "date_of_birth", "age", "height_cm",
        "weight_kg", "preferred_unit", "fitness_goal", "experience_level",
        "preferred_workout_duration_minutes", "workout_intensity",
        "available_equipment", "dietary_preference", "food_allergies",
        "food_restrictions", "timezone", "onboarding_complete", "created_at",
        "updated_at",
    },
}

_STAGE2_COLUMNS = {
    "exercises": {
        "id", "name", "description", "instructions", "primary_muscle_group",
        "secondary_muscle_groups", "category", "difficulty", "exercise_type",
        "required_equipment", "default_sets", "default_reps",
        "default_duration_seconds", "default_rest_seconds", "met_value",
        "safety_notes", "easier_variation_id", "harder_variation_id", "is_active",
        "created_at", "updated_at",
    },
    "workout_sessions": {
        "id", "user_id", "request_key", "session_date", "completed_at", "status",
        "workout_name", "workout_type", "total_duration_minutes",
        "estimated_calories_burned", "xp_awarded", "xp_awarded_at", "notes",
        "created_at", "updated_at",
    },
    "exercise_logs": {
        "id", "session_id", "exercise_id", "request_key", "plan_item_id",
        "sets_completed", "reps_completed", "duration_seconds", "weight_kg",
        "was_skipped", "notes", "exercise_order", "created_at", "updated_at",
    },
    "workout_plan_items": {
        "id", "session_id", "exercise_id", "prescribed_sets", "prescribed_reps",
        "prescribed_duration_seconds", "exercise_order", "created_at", "updated_at",
    },
    "foods": {
        "id", "name", "serving_size", "serving_unit", "calories", "protein_g",
        "carbs_g", "fat_g", "fiber_g", "data_source", "category", "is_vegetarian",
        "is_vegan", "is_gluten_free", "contains_dairy", "contains_nuts",
        "created_at", "updated_at",
    },
    "food_logs": {
        "id", "user_id", "food_id", "request_key", "log_date", "meal_type",
        "servings", "calories_logged", "protein_g_logged", "carbs_g_logged",
        "fat_g_logged", "created_at", "updated_at",
    },
    "user_game_stats": {
        "id", "user_id", "total_xp", "current_level", "current_hp", "max_hp",
        "last_hp_regen", "current_streak", "best_streak", "last_active_date",
        "created_at", "updated_at",
    },
    "xp_transactions": {
        "id", "user_id", "xp_amount", "source_type", "source_id", "description",
        "awarded_at", "created_at", "updated_at",
    },
    "achievements": {
        "id", "key", "name", "description", "icon", "xp_reward", "category",
        "created_at", "updated_at",
    },
    "user_achievements": {
        "id", "user_id", "achievement_id", "unlocked_at", "created_at", "updated_at",
    },
    "streak_activities": {
        "id", "user_id", "activity_date", "workout_session_id", "created_at",
        "updated_at",
    },
}


def _adopt_unversioned_sqlite_schema(config) -> None:
    """Stamp only known, structurally complete legacy schemas; never alter their data."""
    from alembic import command

    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    if "alembic_version" in tables:
        with engine.connect() as connection:
            if connection.execute(text("SELECT version_num FROM alembic_version")).first():
                return

    if not tables.intersection(_STAGE1_COLUMNS):
        return

    def contains_columns(required: dict[str, set[str]]) -> bool:
        return all(
            table in tables
            and columns <= {column["name"] for column in inspector.get_columns(table)}
            for table, columns in required.items()
        )

    if not contains_columns(_STAGE1_COLUMNS):
        raise RuntimeError(
            "The unversioned SQLite database does not match the known Stage 1 schema. "
            "Back it up and inspect its schema before applying migrations."
        )

    stage2_tables = set(_STAGE2_COLUMNS)
    if not tables.intersection(stage2_tables):
        command.stamp(config, "0001_initial")
        return

    if contains_columns(_STAGE2_COLUMNS):
        command.stamp(config, "0004_workout_plan_items")
        return

    raise RuntimeError(
        "The unversioned SQLite database contains an incomplete Stage 2 schema. "
        "Back it up and review its migration history before continuing."
    )
