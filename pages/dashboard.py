"""
Dashboard page — shows real profile data and a summary of available features.
Does NOT display fabricated XP, calories, or streaks in Stage 1.
"""

import streamlit as st
from components.cards import metric_card, section_header, empty_state, info_banner
from services.profile_service import get_profile
from database.connection import get_db_session


def render():
    """Renders the IronPulse dashboard for the logged-in user."""
    user_id = st.session_state.get("user_id")
    username = st.session_state.get("username", "User")

    with get_db_session() as db:
        profile = get_profile(db, user_id)

    display_name = profile.display_name if profile and profile.display_name else username

    # ─── Welcome Header ──────────────────────────────────────────────────────
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, rgba(255,107,53,0.15), rgba(255,140,66,0.05));
            border: 1px solid rgba(255,107,53,0.25);
            border-radius: 16px;
            padding: 1.8rem 2rem;
            margin-bottom: 1.5rem;
        ">
            <h1 style="margin:0;font-size:1.8rem;color:#fff;">
                Welcome back, <span style="color:#FF6B35;">{display_name}</span> 👋
            </h1>
            <p style="margin:0.4rem 0 0;color:#888;font-size:0.9rem;">
                Your IronPulse fitness journey starts here.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ─── Onboarding Banner ───────────────────────────────────────────────────
    if profile is None or not profile.onboarding_complete:
        info_banner(
            "Complete your profile to unlock personalized workouts, nutrition plans, and progress tracking.",
            type="warning",
        )
        if st.button("✏️ Complete Profile Setup", key="dash_complete_profile", type="primary"):
            st.session_state["current_page"] = "Profile"
            st.rerun()

    # ─── Profile Summary Cards ───────────────────────────────────────────────
    section_header("Your Profile Summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        goal_display = {
            "fat_loss": "Fat Loss",
            "muscle_gain": "Muscle Gain",
            "general_fitness": "General Fitness",
            "endurance": "Endurance",
            "maintenance": "Maintenance",
        }
        goal = profile.fitness_goal if profile else None
        metric_card(
            "Fitness Goal",
            goal_display.get(goal, "Not set"),
            icon="🎯",
            color="#FF6B35",
        )

    with col2:
        level = profile.experience_level.capitalize() if profile and profile.experience_level else "Not set"
        metric_card("Experience Level", level, icon="⚡", color="#FF8C42")

    with col3:
        dur = f"{profile.preferred_workout_duration_minutes} min" if profile and profile.preferred_workout_duration_minutes else "Not set"
        metric_card("Workout Duration", dur, icon="⏱️", color="#FFA64D")

    with col4:
        intensity = profile.workout_intensity.capitalize() if profile and profile.workout_intensity else "Not set"
        metric_card("Intensity", intensity, icon="🔥", color="#FFB347")

    # ─── Body Metrics Row ────────────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)

    with col1:
        if profile and profile.weight_kg:
            unit = profile.preferred_unit or "metric"
            if unit == "imperial":
                val = f"{profile.weight_kg * 2.20462:.1f} lbs"
            else:
                val = f"{profile.weight_kg:.1f} kg"
        else:
            val = "Not set"
        metric_card("Weight", val, icon="⚖️", color="#7C6AF7")

    with col2:
        if profile and profile.height_cm:
            unit = profile.preferred_unit or "metric"
            if unit == "imperial":
                total_inches = profile.height_cm / 2.54
                feet = int(total_inches // 12)
                inches = int(total_inches % 12)
                val = f"{feet}'{inches}\""
            else:
                val = f"{profile.height_cm:.0f} cm"
        else:
            val = "Not set"
        metric_card("Height", val, icon="📏", color="#7C6AF7")

    with col3:
        age_val = f"{profile.age} years" if profile and profile.age else "Not set"
        metric_card("Age", age_val, icon="🎂", color="#7C6AF7")

    # ─── Coming Soon Section ─────────────────────────────────────────────────
    section_header("Coming Soon", "Features unlocking in later stages")

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.markdown(
            """
            <div style="
                background:rgba(255,255,255,0.03);
                border:1px solid rgba(255,255,255,0.07);
                border-radius:12px;
                padding:1.2rem;
                text-align:center;
                opacity:0.6;
            ">
                <div style="font-size:2rem;margin-bottom:0.5rem;">🏋️</div>
                <div style="font-weight:600;color:#ccc;font-size:0.9rem;">Workout Engine</div>
                <div style="color:#666;font-size:0.75rem;margin-top:0.2rem;">Personalized routines · Stage 2</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_b:
        st.markdown(
            """
            <div style="
                background:rgba(255,255,255,0.03);
                border:1px solid rgba(255,255,255,0.07);
                border-radius:12px;
                padding:1.2rem;
                text-align:center;
                opacity:0.6;
            ">
                <div style="font-size:2rem;margin-bottom:0.5rem;">🥗</div>
                <div style="font-weight:600;color:#ccc;font-size:0.9rem;">Nutrition Planner</div>
                <div style="color:#666;font-size:0.75rem;margin-top:0.2rem;">Meal planning · Stage 2</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_c:
        st.markdown(
            """
            <div style="
                background:rgba(255,255,255,0.03);
                border:1px solid rgba(255,255,255,0.07);
                border-radius:12px;
                padding:1.2rem;
                text-align:center;
                opacity:0.6;
            ">
                <div style="font-size:2rem;margin-bottom:0.5rem;">🤖</div>
                <div style="font-weight:600;color:#ccc;font-size:0.9rem;">AI Coach</div>
                <div style="color:#666;font-size:0.75rem;margin-top:0.2rem;">Personalized AI guidance · Stage 3</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
