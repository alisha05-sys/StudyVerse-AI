from flask import Blueprint,request,jsonify,session,render_template,redirect
from database.db import get_db_connection
from werkzeug.security import generate_password_hash,check_password_hash
from extensions import oauth
from flask import url_for
from config import Config
auth_bp= Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET","POST"])
def register():
    if request.method=="GET":
        return render_template("register.html")
    
    data= request.get_json()
    name= data.get("name")
    email= data.get("email")
    password=data.get("password")

    if not name or not email or not password:
        return jsonify({
            "message":"All fields are required"}),400
    hashed_password= generate_password_hash(password)
    connection=get_db_connection()
    cursor=connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO users(name,email,password)
            VALUES(%s, %s, %s)
            """,
            (name,email,hashed_password)
        )
        connection.commit()

        return jsonify({
            "message":"User registered successfully"
        }),201

    except Exception as e:
        connection.rollback()
        return jsonify({
            "message":"Registration failed",
            "error":str(e)
        }),500

    finally:
        cursor.close()
        connection.close()

@auth_bp.route("/login", methods=["GET","POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    data=request.get_json()
    email= data.get("email")
    password= data.get("password")

    if not email or not password:
        return jsonify({
            "message": "Email and password are required"
        }),400

    connection= get_db_connection()
    if Config.DATABASE_URL:
        cursor = connection.cursor()
    else:
        cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM users WHERE email= %s",
            (email,)
        )

        user = cursor.fetchone()

        if not user:
            return jsonify({
                "message": "Invalid email or password"
            }),401

        if not check_password_hash(user["password"],password):
            return jsonify({
                "message": "Invalid email or password"
            }),401
        session["user_id"]=user["id"]

        return jsonify({
            "message": "Login successful",
            "user":{
                "id": user["id"],
                "name":user["name"],
                "email":user["email"]
            }
        }),200

    finally:
        cursor.close()
        connection.close()

@auth_bp.route("/profile", methods=["GET"])
def profile():
    if "user_id" not in session:
        return jsonify({
            "message": "Please login first"
        }),401

    return jsonify({
        "message": "You are logged in",
        "user_id" : session["user_id"]
    }),200

@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()

    return redirect("/login")


@auth_bp.route("/google/login")
def google_login():
    redirect_uri = url_for("auth.google_callback", _external=True)

    return oauth.google.authorize_redirect(redirect_uri)


@auth_bp.route("/google/callback")
def google_callback():
    token = oauth.google.authorize_access_token()

    user_info = token.get("userinfo")

    if not user_info:
        user_info = oauth.google.userinfo()

    email = user_info.get("email")
    name = user_info.get("name")
    email_verified = user_info.get("email_verified")

    if not email or email_verified is not True:
        return "Google email could not be verified.", 400

    connection = get_db_connection()
    if Config.DATABASE_URL:
        cursor = connection.cursor()
    else:
        cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        if user:
            user_id = user["id"]

        else:
            if Config.DATABASE_URL:
                cursor.execute(
                    """
                    INSERT INTO users (name, email, password)
                    VALUES (%s, %s, NULL)
                    RETURNING id
                    """,
                    (name or email.split("@")[0], email)
                )

                user_id = cursor.fetchone()["id"]

            else:
                cursor.execute(
                    """
                    INSERT INTO users (name, email, password)
                    VALUES (%s, %s, NULL)
                    """,
                    (name or email.split("@")[0], email)
                )

                user_id = cursor.lastrowid

            connection.commit()
        
        session.clear()
        session["user_id"] = user_id

        return redirect("/dashboard")

    except Exception as e:
        connection.rollback()
        print("Google login error:", e)
        return "Google login failed. Please try again.", 500

    finally:
        cursor.close()
        connection.close()
