from flask import Flask, render_template,session,redirect
from config import Config
from routes.auth_routes import auth_bp
from routes.study_plan_routes import study_plan_bp
from routes.pomodoro_routes import pomodoro_bp
from routes.dashboard_routes import dashboard_bp
from extensions import oauth
from routes.notes_routes import notes_bp
app= Flask(__name__)

#Load application configuration
app.config.from_object(Config)
oauth.init_app(app)

oauth.register(
    name="google",
    client_id=app.config["GOOGLE_CLIENT_ID"],
    client_secret=app.config["GOOGLE_CLIENT_SECRET"],
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={
        "scope": "openid email profile"
    }
)
# Register authentication routes
app.register_blueprint(auth_bp)

app.register_blueprint(study_plan_bp)
app.register_blueprint(pomodoro_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(notes_bp)

@app.route("/")
def home():
    if "user_id" in session:
        return redirect("/dashboard")

    return redirect("/login")


@app.route("/pomodoro")
def pomodoro_page():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("pomodoro.html")


@app.route("/notes")
def notes_page():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("notes.html")

@app.route("/login")
def login_page():
    return render_template("login.html")

if __name__=="__main__":
    app.run(debug=True)

