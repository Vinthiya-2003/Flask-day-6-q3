from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Workout

app = Flask(__name__)
app.config['SECRET_KEY'] = "secret"
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///fitness.db"
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.before_request
def create_tables():
    db.create_all()


# Register
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if len(password) < 8:
            flash("Password must be at least 8 characters")
            return redirect(url_for("register"))

        hashed_pw = generate_password_hash(password)
        user = User(username=username, password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        flash("Registered successfully!")
        return redirect(url_for("login"))
    return render_template("register.html")

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash(f"Welcome back, {user.username}!")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials")
    return render_template("login.html")

# Dashboard
@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    if request.method == "POST":
        workout_type = request.form["workout_type"]
        duration = request.form["duration"]
        session["last_workout"] = workout_type  # store in session

        workout = Workout(workout_type=workout_type, duration=duration, user_id=current_user.id)
        db.session.add(workout)
        db.session.commit()
        flash("Workout logged!")
        return redirect(url_for("dashboard"))

    last = session.get("last_workout", "None")
    return render_template("dashboard.html", last=last)

# History
@app.route("/history")
@login_required
def history():
    workouts = Workout.query.filter_by(user_id=current_user.id).all()
    return render_template("history.html", workouts=workouts)

# Profile Update
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        current_pw = request.form["current_pw"]
        new_pw = request.form["new_pw"]

        if check_password_hash(current_user.password, current_pw):
            current_user.password = generate_password_hash(new_pw)
            db.session.commit()
            flash("Password updated!")
        else:
            flash("Current password incorrect")
    return render_template("profile.html")

# Logout
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully")
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
