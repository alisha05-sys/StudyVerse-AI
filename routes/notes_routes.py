
from flask import Blueprint, request, jsonify, session
from database.db import get_db_connection
from google import genai
from config import Config


# Blueprint initialization
notes_bp = Blueprint("notes", __name__)

# Gemini client initialization
client = genai.Client(api_key=Config.GEMINI_API_KEY)


# ---------------------------------
# AI NOTES GENERATION
# ---------------------------------

def generate_ai_notes(text):

    prompt = f"""
    You are an AI study assistant.

    Analyze the following study material and generate:

    1. SUMMARY:
    A clear and easy-to-understand summary.

    2. KEY POINTS:
    Important points in bullet format.

    3. KEY CONCEPTS:
    Important concepts with short explanations.

    Use simple language suitable for college students.

    Study Material:
    {text}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


# ---------------------------------
# SAVE NOTES IN DATABASE
# ---------------------------------

def save_notes(user_id, original_text, generated_notes):

    connection = get_db_connection()

    if Config.DATABASE_URL:
        cursor = connection.cursor()
    else:
        cursor = connection.cursor(dictionary=True)

    try:
        if Config.DATABASE_URL:
            cursor.execute(
                """
                INSERT INTO notes (user_id, original_text, generated_notes)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (user_id, original_text, generated_notes)
            )

            note_id = cursor.fetchone()["id"]

        else:
            cursor.execute(
                """
                INSERT INTO notes (user_id, original_text, generated_notes)
                VALUES (%s, %s, %s)
                """,
                (user_id, original_text, generated_notes)
            )

            note_id = cursor.lastrowid

        connection.commit()
        return note_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
# ---------------------------------
# GENERATE NOTES API
# ---------------------------------

@notes_bp.route("/notes/generate", methods=["POST"])
def generate_notes():

    # Check login
    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    # Get input
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"message": "Invalid request"}), 400

    text = data.get("text")

    if not isinstance(text, str) or not text.strip():
        return jsonify({"message": "Please provide valid notes"}), 400

    try:
        # Generate notes using Gemini
        generated_notes = generate_ai_notes(text)

        if not generated_notes:
            return jsonify({
                "message": "AI could not generate notes"
            }), 500

        # Save generated notes
        note_id = save_notes(
            session["user_id"],
            text,
            generated_notes
        )

        return jsonify({
            "message": "Notes generated and saved successfully",
            "note_id": note_id,
            "generated_notes": generated_notes
        }), 200

    except Exception as e:
        print("Notes generation error:", e)

        return jsonify({
            "message": "Failed to generate or save notes"
        }), 500


# ---------------------------------
# NOTES HISTORY API
# ---------------------------------

@notes_bp.route("/notes/history", methods=["GET"])
def notes_history():

    # Check login
    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, original_text, generated_notes, created_at
            FROM notes
            WHERE user_id = %s
            ORDER BY created_at DESC
            """,
            (session["user_id"],)
        )

        notes = cursor.fetchall()

        return jsonify({
            "message": "Notes history fetched successfully",
            "notes": notes
        }), 200

    except Exception as e:
        print("Notes history error:", e)

        return jsonify({
            "message": "Failed to fetch notes history"
        }), 500

    finally:
        cursor.close()
        connection.close()



# ---------------------------------
# DELETE SAVED NOTE
# ---------------------------------

@notes_bp.route("/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):

    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            DELETE FROM notes
            WHERE id = %s AND user_id = %s
            """,
            (note_id, session["user_id"])
        )

        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({"message": "Note not found"}), 404

        return jsonify({
            "message": "Note deleted successfully"
        }), 200

    except Exception as e:
        connection.rollback()
        print("Notes deletion error:", e)

        return jsonify({
            "message": "Failed to delete note"
        }), 500

    finally:
        cursor.close()
        connection.close()