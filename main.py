from flask import Flask, render_template, url_for, redirect, request, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
import random
import requests
from flask import jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin, login_user, LoginManager, login_required, current_user, logout_user

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config['SECRET_KEY'] = 'secret-key-goes-here'

class Base(DeclarativeBase):
  pass

db = SQLAlchemy(model_class=Base)

db.init_app(app)

# Configure Flask-Login's Login Manager
login_manager = LoginManager()
login_manager.init_app(app)


# Create a user_loader callback
@login_manager.user_loader
def load_user(user_id):
    return db.get_or_404(User, user_id)

class User(UserMixin,db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True,nullable=False)
    email: Mapped[str] = mapped_column()
    password: Mapped[str] = mapped_column()

with app.app_context():
    db.create_all()



@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register",methods=["POST"])
def register():
    name = request.form["name"]
    email = request.form["email"]
    password = request.form["password"]

    hash_password = generate_password_hash(password,method='pbkdf2:sha256',salt_length=8)

    users = User(name=name,email=email,password=hash_password)
    db.session.add(users)
    db.session.commit()
    flash("You've already signed up with that email, log in instead!")
    return "user created successfully"


@app.route("/login" ,methods=["POST"])
def login():
    email = request.form["email"]
    password = request.form["password"]

    get_record = db.session.execute(db.select(User).where(User.email == email)).scalar()

    if  get_record :
       hashed_password = check_password_hash(get_record.password, password)
       if hashed_password:
          login_user(get_record)
          flash("You've already signed up with that email, log in instead!")
          return "logged in"
    else:
        return "no email registered"


    return None


@app.route("/user")
@login_required
def user():
    return "logged in"


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return "logged out"



if __name__ == "__main__":
    app.run(debug=True)