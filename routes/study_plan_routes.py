
from flask import Blueprint, request, jsonify, session, render_template, redirect
from database.db import get_db_connection
from services.ai_service import generate_study_plan
from config import Config

study_plan_bp = Blueprint("study_plan", __name__)


def get_cursor(connection):
    if Config.DATABASE_URL:
        return connection.cursor()
    return connection.cursor(dictionary=True)


@study_plan_bp.route("/study-plans", methods=["POST"])
def create_study_plan():

    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    data = request.get_json(silent=True) or {}

    subject = data.get("subject")
    exam_date = data.get("exam_date")
    current_level = data.get("current_level")
    daily_hours = data.get("daily_hours")
    topics = data.get("topics")
    goal = data.get("goal")

    if not subject or not goal:
        return jsonify({
            "message": "Subject and goal are required"
        }), 400

    generated_plan = generate_study_plan(
        subject,
        exam_date,
        current_level,
        daily_hours,
        topics,
        goal
    )

    connection = get_db_connection()
    cursor = get_cursor(connection)

    try:
        if Config.DATABASE_URL:
            cursor.execute(
                """
                INSERT INTO study_plans
                (user_id, subject, exam_date, current_level,
                daily_hours, topics, goal, generated_plan)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    session["user_id"],
                    subject,
                    exam_date,
                    current_level,
                    daily_hours,
                    topics,
                    goal,
                    generated_plan
                )
            )

            study_plan_id = cursor.fetchone()["id"]

        else:
            cursor.execute(
                """
                INSERT INTO study_plans
                (user_id, subject, exam_date, current_level,
                daily_hours, topics, goal, generated_plan)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    session["user_id"],
                    subject,
                    exam_date,
                    current_level,
                    daily_hours,
                    topics,
                    goal,
                    generated_plan
                )
            )

            study_plan_id = cursor.lastrowid

        connection.commit()

        return jsonify({
            "message": "Study plan created successfully",
            "study_plan_id": study_plan_id
        }), 201

    except Exception as e:
        connection.rollback()

        return jsonify({
            "message": "Failed to create study plan",
            "error": str(e)
        }), 500

    finally:
        cursor.close()
        connection.close()


@study_plan_bp.route("/study-plans", methods=["GET"])
def get_study_plans():

    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    connection = get_db_connection()
    cursor = get_cursor(connection)

    try:
        cursor.execute(
            """
            SELECT *
            FROM study_plans
            WHERE user_id = %s
            """,
            (session["user_id"],)
        )

        study_plans = cursor.fetchall()

        return jsonify({
            "study_plans": study_plans
        }), 200

    finally:
        cursor.close()
        connection.close()


@study_plan_bp.route("/study-plans/<int:plan_id>", methods=["GET"])
def get_single_study_plan(plan_id):

    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    connection = get_db_connection()
    cursor = get_cursor(connection)

    try:
        cursor.execute(
            """
            SELECT *
            FROM study_plans
            WHERE id = %s AND user_id = %s
            """,
            (plan_id, session["user_id"])
        )

        study_plan = cursor.fetchone()

        if not study_plan:
            return jsonify({
                "message": "Study plan not found"
            }), 404

        return jsonify({
            "study_plan": study_plan
        }), 200

    finally:
        cursor.close()
        connection.close()


@study_plan_bp.route("/study-plans/<int:plan_id>", methods=["DELETE"])
def delete_study_plan(plan_id):

    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    connection = get_db_connection()
    cursor = get_cursor(connection)

    try:
        cursor.execute(
            """
            SELECT id
            FROM study_plans
            WHERE id = %s AND user_id = %s
            """,
            (plan_id, session["user_id"])
        )

        study_plan = cursor.fetchone()

        if not study_plan:
            return jsonify({
                "message": "Study plan not found"
            }), 404

        cursor.execute(
            """
            DELETE FROM study_plans
            WHERE id = %s AND user_id = %s
            """,
            (plan_id, session["user_id"])
        )

        connection.commit()

        return jsonify({
            "message": "Study plan deleted successfully"
        }), 200

    except Exception as e:
        connection.rollback()

        return jsonify({
            "message": "Failed to delete study plan",
            "error": str(e)
        }), 500

    finally:
        cursor.close()
        connection.close()


@study_plan_bp.route("/study-plans/<int:plan_id>", methods=["PUT"])
def update_study_plan(plan_id):

    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    data = request.get_json(silent=True) or {}

    subject = data.get("subject")
    exam_date = data.get("exam_date")
    current_level = data.get("current_level")
    daily_hours = data.get("daily_hours")
    topics = data.get("topics")
    goal = data.get("goal")

    if all(value is None for value in [
        subject,
        exam_date,
        current_level,
        daily_hours,
        topics,
        goal
    ]):
        return jsonify({
            "message": "At least one field is required to update"
        }), 400

    connection = get_db_connection()
    cursor = get_cursor(connection)

    try:
        cursor.execute(
            """
            SELECT id
            FROM study_plans
            WHERE id = %s AND user_id = %s
            """,
            (plan_id, session["user_id"])
        )

        study_plan = cursor.fetchone()

        if not study_plan:
            return jsonify({
                "message": "Study plan not found"
            }), 404

        updates = []
        values = []

        if subject is not None:
            updates.append("subject = %s")
            values.append(subject)

        if exam_date is not None:
            updates.append("exam_date = %s")
            values.append(exam_date)

        if current_level is not None:
            updates.append("current_level = %s")
            values.append(current_level)

        if daily_hours is not None:
            updates.append("daily_hours = %s")
            values.append(daily_hours)

        if topics is not None:
            updates.append("topics = %s")
            values.append(topics)

        if goal is not None:
            updates.append("goal = %s")
            values.append(goal)

        query = f"""
            UPDATE study_plans
            SET {", ".join(updates)}
            WHERE id = %s AND user_id = %s
        """

        values.extend([plan_id, session["user_id"]])

        cursor.execute(query, tuple(values))
        connection.commit()

        return jsonify({
            "message": "Study plan updated successfully",
            "study_plan_id": plan_id
        }), 200

    except Exception as e:
        connection.rollback()

        return jsonify({
            "message": "Failed to update study plan",
            "error": str(e)
        }), 500

    finally:
        cursor.close()
        connection.close()


@study_plan_bp.route("/study-plans-page")
def study_plans_page():

    if "user_id" not in session:
        return redirect("/login")

    return render_template("study_plans.html")
