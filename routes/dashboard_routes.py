from flask import Blueprint, redirect,render_template,session
from database.db import get_db_connection
from config import Config

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    connection = get_db_connection()
    if Config.DATABASE_URL:
        cursor = connection.cursor()
    else:
        cursor = connection.cursor(dictionary=True)

    try:
        user_id = session["user_id"]

        cursor.execute(
            "SELECT name FROM users WHERE id = %s",
            (user_id,)
        )
        user = cursor.fetchone()

        if not user:
            session.clear()
            return redirect("/login")

        cursor.execute(
            """
            SELECT COUNT(*) AS total_plans
            FROM study_plans
            WHERE user_id = %s
            """,
            (user_id,)
        )

        plan_stats = cursor.fetchone()
        cursor.execute(
            """
            SELECT
                COUNT(
                    CASE
                        WHEN session_type = 'focus'
                        AND completed = TRUE
                        THEN 1
                    END
                ) AS completed_sessions,

                COALESCE(
                    SUM(
                        CASE
                            WHEN session_type = 'focus'
                            AND completed = TRUE
                            THEN duration_minutes
                            ELSE 0
                        END
                    ), 0
                ) AS total_focus_minutes

            FROM focus_sessions
            WHERE user_id = %s
            """,
            (user_id,)
        )
        focus_stats = cursor.fetchone()

        # Get the five most recent Pomodoro sessions
        cursor.execute(
            """
            SELECT session_type, duration_minutes,
                   completed, started_at
            FROM focus_sessions
            WHERE user_id = %s
            ORDER BY started_at DESC
            LIMIT 5
            """,
            (user_id,)
        )
        recent_sessions = cursor.fetchall()

        return render_template(
            "dashboard.html",
            user=user,
            plan_stats=plan_stats,
            focus_stats=focus_stats,
            recent_sessions=recent_sessions
        )

    finally:
        cursor.close()
        connection.close()
