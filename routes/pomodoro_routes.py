
from flask import Blueprint, request, jsonify, session
from database.db import get_db_connection
from config import Config

pomodoro_bp = Blueprint("pomodoro", __name__)


def get_cursor(connection):
    if Config.DATABASE_URL:
        return connection.cursor()
    return connection.cursor(dictionary=True)


@pomodoro_bp.route("/pomodoro/start", methods=["POST"])
def start_focus_session():

    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    data = request.get_json(silent=True) or {}
    session_type = data.get("session_type", "focus")

    if session_type == "focus":
        duration = 50
    elif session_type == "short_break":
        duration = 10
    elif session_type == "long_break":
        duration = 30
    else:
        return jsonify({"message": "Invalid session type"}), 400

    connection = get_db_connection()
    cursor = get_cursor(connection)

    try:
        if Config.DATABASE_URL:
            cursor.execute(
                """
                INSERT INTO focus_sessions
                    (user_id, session_type, duration_minutes)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (session["user_id"], session_type, duration)
            )

            session_id = cursor.fetchone()["id"]

        else:
            cursor.execute(
                """
                INSERT INTO focus_sessions
                    (user_id, session_type, duration_minutes)
                VALUES (%s, %s, %s)
                """,
                (session["user_id"], session_type, duration)
            )

            session_id = cursor.lastrowid

        connection.commit()

        return jsonify({
            "message": "Pomodoro session started successfully",
            "session_id": session_id,
            "session_type": session_type,
            "duration_minutes": duration
        }), 201

    except Exception as e:
        connection.rollback()
        return jsonify({
            "message": "Failed to start Pomodoro session",
            "error": str(e)
        }), 500

    finally:
        cursor.close()
        connection.close()


@pomodoro_bp.route(
    "/pomodoro/complete/<int:session_id>",
    methods=["PUT"]
)
def complete_focus_session(session_id):

    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    connection = get_db_connection()
    cursor = get_cursor(connection)

    try:
        cursor.execute(
            """
            SELECT id, completed
            FROM focus_sessions
            WHERE id = %s AND user_id = %s
            """,
            (session_id, session["user_id"])
        )

        focus_session = cursor.fetchone()

        if not focus_session:
            return jsonify({
                "message": "Focus session not found"
            }), 404

        completed = (
            focus_session["completed"]
            if Config.DATABASE_URL
            else focus_session["completed"]
        )

        if completed:
            return jsonify({
                "message": "Session is already completed"
            }), 400

        cursor.execute(
            """
            UPDATE focus_sessions
            SET completed = TRUE,
                completed_at = CURRENT_TIMESTAMP
            WHERE id = %s AND user_id = %s
            """,
            (session_id, session["user_id"])
        )

        connection.commit()

        return jsonify({
            "message": "Pomodoro session completed successfully",
            "session_id": session_id
        }), 200

    except Exception as e:
        connection.rollback()
        return jsonify({
            "message": "Failed to complete Pomodoro session",
            "error": str(e)
        }), 500

    finally:
        cursor.close()
        connection.close()


@pomodoro_bp.route("/pomodoro/history", methods=["GET"])
def get_pomodoro_history():

    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    connection = get_db_connection()
    cursor = get_cursor(connection)

    try:
        cursor.execute(
            """
            SELECT
                id,
                session_type,
                duration_minutes,
                completed,
                started_at,
                completed_at
            FROM focus_sessions
            WHERE user_id = %s
            ORDER BY started_at DESC
            """,
            (session["user_id"],)
        )

        sessions = cursor.fetchall()

        return jsonify({
            "message": "Pomodoro history retrieved successfully",
            "total_sessions": len(sessions),
            "sessions": sessions
        }), 200

    except Exception as e:
        return jsonify({
            "message": "Failed to retrieve Pomodoro history",
            "error": str(e)
        }), 500

    finally:
        cursor.close()
        connection.close()


@pomodoro_bp.route("/pomodoro/stats", methods=["GET"])
def get_pomodoro_stats():

    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    connection = get_db_connection()
    cursor = get_cursor(connection)

    try:
        cursor.execute(
            """
            SELECT
                COUNT(
                    CASE
                        WHEN session_type = 'focus'
                         AND completed = TRUE
                        THEN 1
                    END
                ) AS completed_focus_sessions,

                COALESCE(
                    SUM(
                        CASE
                            WHEN session_type = 'focus'
                             AND completed = TRUE
                            THEN duration_minutes
                            ELSE 0
                        END
                    ), 0
                ) AS total_focus_minutes,

                COUNT(
                    CASE
                        WHEN session_type IN ('short_break', 'long_break')
                         AND completed = TRUE
                        THEN 1
                    END
                ) AS completed_breaks,

                COUNT(
                    CASE
                        WHEN completed = FALSE
                        THEN 1
                    END
                ) AS incomplete_sessions

            FROM focus_sessions
            WHERE user_id = %s
            """,
            (session["user_id"],)
        )

        stats = cursor.fetchone()

        return jsonify({
            "message": "Pomodoro statistics retrieved successfully",
            "stats": stats
        }), 200

    except Exception as e:
        return jsonify({
            "message": "Failed to retrieve Pomodoro statistics",
            "error": str(e)
        }), 500

    finally:
        cursor.close()
        connection.close()
