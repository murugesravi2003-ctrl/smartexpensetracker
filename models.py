from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


# ---------------- USER ---------------- #

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), unique=True, nullable=False)

    full_name = db.Column(db.String(150), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False)

    password = db.Column(db.String(200), nullable=False)

    mobile = db.Column(db.String(15))

    dob = db.Column(db.String(20))

    gender = db.Column(db.String(20))

    address = db.Column(db.Text)

    city = db.Column(db.String(100))

    state = db.Column(db.String(100))

    pincode = db.Column(db.String(10))

    occupation = db.Column(db.String(100))

    monthly_income = db.Column(db.Float, default=0)

    financial_goal = db.Column(db.String(200))

    profile_photo = db.Column(db.String(200), default="default.png")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ---------------- CATEGORY ---------------- #

class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), unique=True, nullable=False)


# ---------------- INCOME ---------------- #

class Income(db.Model):
    __tablename__ = "income"

    id = db.Column(db.Integer, primary_key=True)

    source = db.Column(db.String(150), nullable=False)

    amount = db.Column(db.Float, nullable=False)

    notes = db.Column(db.Text)

    date = db.Column(db.DateTime, default=datetime.utcnow)
    # ---------------- EXPENSE ---------------- #

class Expense(db.Model):
    __tablename__ = "expenses"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(150), nullable=False)

    category = db.Column(db.String(100), nullable=False)

    amount = db.Column(db.Float, nullable=False)

    notes = db.Column(db.Text)

    receipt = db.Column(db.String(200))

    date = db.Column(db.DateTime, default=datetime.utcnow)


# ---------------- BUDGET ---------------- #

class Budget(db.Model):
    __tablename__ = "budgets"

    id = db.Column(db.Integer, primary_key=True)

    amount = db.Column(db.Float, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ---------------- SAVING ---------------- #

class Saving(db.Model):
    __tablename__ = "savings"

    id = db.Column(db.Integer, primary_key=True)

    goal_name = db.Column(db.String(150), nullable=False)

    target_amount = db.Column(db.Float, nullable=False)

    saved_amount = db.Column(db.Float, default=0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ---------------- NOTIFICATION ---------------- #

class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)

    message = db.Column(db.Text, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    is_read = db.Column(db.Boolean, default=False)