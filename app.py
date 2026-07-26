from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response
from werkzeug.utils import secure_filename

from config import Config
from models import *

from datetime import datetime

import os
import csv
import io
import pandas as pd

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

with app.app_context():
    db.create_all()


# ---------------- HOME ---------------- #

@app.route("/")
def home():

    if "user_id" not in session:
        return redirect(url_for("login"))

    incomes = Income.query.all()
    expenses = Expense.query.all()

    total_income = sum(i.amount for i in incomes)
    total_expense = sum(e.amount for e in expenses)
    balance = total_income - total_expense

    return render_template(
        "index.html",
        incomes=incomes,
        expenses=expenses,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance
    )


# ---------------- REGISTER ---------------- #

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        user = User(
            username=request.form["username"],
            full_name=request.form["full_name"],
            email=request.form["email"],
            password=request.form["password"],
            mobile=request.form["mobile"],
            dob=request.form["dob"],
            gender=request.form["gender"],
            address=request.form["address"],
            city=request.form["city"],
            state=request.form["state"],
            pincode=request.form["pincode"],
            occupation=request.form["occupation"],
            monthly_income=float(request.form["monthly_income"] or 0),
            financial_goal=request.form["financial_goal"]
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration Successful")

        return redirect(url_for("login"))

    return render_template("register.html")


# ---------------- LOGIN ---------------- #

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:

            session["user_id"] = user.id
            session["username"] = user.username

            return redirect(url_for("home"))

        flash("Invalid Email or Password")

    return render_template("login.html")


# ---------------- LOGOUT ---------------- #

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))
    # ---------------- ADD INCOME ---------------- #

@app.route("/add_income", methods=["POST"])
def add_income():

    if "user_id" not in session:
        return redirect(url_for("login"))

    income = Income(
        source=request.form["source"],
        amount=float(request.form["amount"]),
        notes=request.form["notes"]
    )

    db.session.add(income)
    db.session.commit()

    flash("Income Added Successfully")

    return redirect(url_for("home"))


# ---------------- ADD EXPENSE ---------------- #

@app.route("/add_expense", methods=["POST"])
def add_expense():

    if "user_id" not in session:
        return redirect(url_for("login"))

    receipt = ""

    if "receipt" in request.files:

        file = request.files["receipt"]

        if file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            receipt = filename

    expense = Expense(
        title=request.form["title"],
        category=request.form["category"],
        amount=float(request.form["amount"]),
        notes=request.form["notes"],
        receipt=receipt
    )

    db.session.add(expense)
    db.session.commit()

    flash("Expense Added Successfully")

    return redirect(url_for("home"))


# ---------------- EDIT EXPENSE ---------------- #

@app.route("/edit_expense/<int:id>", methods=["GET", "POST"])
def edit_expense(id):

    expense = Expense.query.get_or_404(id)

    if request.method == "POST":

        expense.title = request.form["title"]
        expense.category = request.form["category"]
        expense.amount = float(request.form["amount"])
        expense.notes = request.form["notes"]

        db.session.commit()

        flash("Expense Updated Successfully")

        return redirect(url_for("home"))

    return render_template("edit_expense.html", expense=expense)


# ---------------- DELETE EXPENSE ---------------- #

@app.route("/delete_expense/<int:id>")
def delete_expense(id):

    expense = Expense.query.get_or_404(id)

    db.session.delete(expense)
    db.session.commit()

    flash("Expense Deleted Successfully")

    return redirect(url_for("home"))


# ---------------- BUDGET ---------------- #

@app.route("/budget")
def budget():

    budget = Budget.query.first()

    total_expense = sum(e.amount for e in Expense.query.all())

    return render_template(
        "budget.html",
        budget=budget,
        total_expense=total_expense
    )


# ---------------- SET BUDGET ---------------- #

@app.route("/set_budget", methods=["POST"])
def set_budget():

    amount = float(request.form["amount"])

    budget = Budget.query.first()

    if budget:
        budget.amount = amount
    else:
        budget = Budget(amount=amount)
        db.session.add(budget)

    db.session.commit()

    total_expense = sum(e.amount for e in Expense.query.all())

    if total_expense > amount:

        notify = Notification(
            title="Budget Exceeded",
            message="You have exceeded your monthly budget."
        )

        db.session.add(notify)

    elif total_expense >= amount * 0.8:

        notify = Notification(
            title="Budget Alert",
            message="You have used 80% of your monthly budget."
        )

        db.session.add(notify)

    db.session.commit()

    flash("Budget Saved Successfully")

    return redirect(url_for("budget"))
    # ---------------- PROFILE ---------------- #

@app.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    return render_template("profile.html", user=user)


# ---------------- EDIT PROFILE ---------------- #

@app.route("/edit_profile", methods=["GET", "POST"])
def edit_profile():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    if request.method == "POST":

        user.full_name = request.form["full_name"]
        user.username = request.form["username"]
        user.email = request.form["email"]
        user.mobile = request.form["mobile"]
        user.dob = request.form["dob"]
        user.gender = request.form["gender"]
        user.address = request.form["address"]
        user.city = request.form["city"]
        user.state = request.form["state"]
        user.pincode = request.form["pincode"]
        user.occupation = request.form["occupation"]
        user.monthly_income = float(request.form["monthly_income"] or 0)
        user.financial_goal = request.form["financial_goal"]

        if "profile_photo" in request.files:

            file = request.files["profile_photo"]

            if file.filename != "":

                filename = secure_filename(file.filename)

                file.save(
                    os.path.join(
                        app.config["UPLOAD_FOLDER"],
                        filename
                    )
                )

                user.profile_photo = filename

        db.session.commit()

        flash("Profile Updated Successfully")

        return redirect(url_for("profile"))

    return render_template("edit_profile.html", user=user)


# ---------------- DELETE PROFILE PHOTO ---------------- #

@app.route("/delete_profile_photo")
def delete_profile_photo():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    user.profile_photo = "default.png"

    db.session.commit()

    flash("Profile Photo Removed")

    return redirect(url_for("edit_profile"))
    # ---------------- CHANGE PASSWORD ---------------- #

@app.route("/change_password", methods=["GET", "POST"])
def change_password():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    if request.method == "POST":

        current_password = request.form["current_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        if user.password != current_password:
            flash("Current password is incorrect")
            return redirect(url_for("change_password"))

        if new_password != confirm_password:
            flash("New passwords do not match")
            return redirect(url_for("change_password"))

        user.password = new_password

        db.session.commit()

        flash("Password Changed Successfully")

        return redirect(url_for("profile"))

    return render_template("change_password.html")


# ---------------- CATEGORIES ---------------- #

@app.route("/categories")
def categories():

    data = Category.query.all()

    return render_template("categories.html", categories=data)


@app.route("/add_category", methods=["POST"])
def add_category():

    name = request.form["name"]

    category = Category(name=name)

    db.session.add(category)
    db.session.commit()

    flash("Category Added Successfully")

    return redirect(url_for("categories"))


@app.route("/edit_category/<int:id>", methods=["GET", "POST"])
def edit_category(id):

    category = Category.query.get_or_404(id)

    if request.method == "POST":

        category.name = request.form["name"]

        db.session.commit()

        flash("Category Updated Successfully")

        return redirect(url_for("categories"))

    return render_template("edit_category.html", category=category)


@app.route("/delete_category/<int:id>")
def delete_category(id):

    category = Category.query.get_or_404(id)

    db.session.delete(category)
    db.session.commit()

    flash("Category Deleted Successfully")

    return redirect(url_for("categories"))


# ---------------- HISTORY ---------------- #

@app.route("/history")
def history():

    incomes = Income.query.order_by(Income.date.desc()).all()

    expenses = Expense.query.order_by(Expense.date.desc()).all()

    return render_template(
        "history.html",
        incomes=incomes,
        expenses=expenses
    )


# ---------------- SEARCH ---------------- #

@app.route("/search", methods=["GET"])
def search():

    keyword = request.args.get("keyword", "")

    expenses = Expense.query.filter(
        Expense.title.contains(keyword)
    ).all()

    return render_template(
        "search.html",
        expenses=expenses,
        keyword=keyword
    )
    # ---------------- REPORTS ---------------- #

@app.route("/reports")
def reports():

    incomes = Income.query.all()
    expenses = Expense.query.all()

    total_income = sum(i.amount for i in incomes)
    total_expense = sum(e.amount for e in expenses)
    balance = total_income - total_expense

    return render_template(
        "reports.html",
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        incomes=incomes,
        expenses=expenses
    )


# ---------------- NOTIFICATIONS ---------------- #

@app.route("/notifications")
def notifications():

    notifications = Notification.query.order_by(
        Notification.created_at.desc()
    ).all()

    return render_template(
        "notifications.html",
        notifications=notifications
    )


# ---------------- MARK NOTIFICATION AS READ ---------------- #

@app.route("/notification/read/<int:id>")
def mark_notification(id):

    notification = Notification.query.get_or_404(id)

    notification.is_read = True

    db.session.commit()

    return redirect(url_for("notifications"))


# ---------------- AI FINANCIAL SUGGESTIONS ---------------- #

@app.route("/ai")
def ai():

    total_income = sum(i.amount for i in Income.query.all())
    total_expense = sum(e.amount for e in Expense.query.all())

    suggestions = []

    if total_income == 0:
        suggestions.append("Add your income to receive financial suggestions.")

    elif total_expense > total_income:
        suggestions.append("Your expenses are higher than your income. Reduce unnecessary spending.")

    elif total_expense >= total_income * 0.8:
        suggestions.append("You have spent more than 80% of your income. Spend carefully.")

    else:
        suggestions.append("Great! Your spending is under control.")

    savings = total_income - total_expense

    if savings > 10000:
        suggestions.append("Consider investing in Mutual Funds or Fixed Deposits.")

    elif savings > 5000:
        suggestions.append("Start a SIP investment for long-term wealth creation.")

    else:
        suggestions.append("Focus on increasing your monthly savings.")

    return render_template(
        "chatbot.html",
        suggestions=suggestions,
        income=total_income,
        expense=total_expense,
        savings=savings
    )
    # ---------------- EXPORT CSV ---------------- #

@app.route("/export/csv")
def export_csv():

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["Title", "Category", "Amount", "Date"])

    expenses = Expense.query.all()

    for expense in expenses:
        writer.writerow([
            expense.title,
            expense.category,
            expense.amount,
            expense.date.strftime("%Y-%m-%d")
        ])

    response = make_response(output.getvalue())

    response.headers["Content-Disposition"] = "attachment; filename=expenses.csv"
    response.headers["Content-Type"] = "text/csv"

    return response


# ---------------- EXPORT EXCEL ---------------- #

@app.route("/export/excel")
def export_excel():

    expenses = Expense.query.all()

    data = []

    for expense in expenses:
        data.append({
            "Title": expense.title,
            "Category": expense.category,
            "Amount": expense.amount,
            "Date": expense.date.strftime("%Y-%m-%d")
        })

    df = pd.DataFrame(data)

    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)

    response = make_response(output.getvalue())

    response.headers["Content-Disposition"] = "attachment; filename=expenses.xlsx"
    response.headers["Content-Type"] = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    return response


# ---------------- EXPORT PDF ---------------- #

@app.route("/export/pdf")
def export_pdf():

    buffer = io.BytesIO()

    pdf = canvas.Canvas(buffer, pagesize=letter)

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(180, 770, "Expense Report")

    y = 730

    expenses = Expense.query.all()

    pdf.setFont("Helvetica", 11)

    for expense in expenses:

        pdf.drawString(
            40,
            y,
            f"{expense.title} | {expense.category} | ₹{expense.amount}"
        )

        y -= 20

        if y < 50:
            pdf.showPage()
            y = 770

    pdf.save()

    buffer.seek(0)

    response = make_response(buffer.read())

    response.headers["Content-Disposition"] = "attachment; filename=expenses.pdf"
    response.headers["Content-Type"] = "application/pdf"

    return response
    # ---------------- SAVINGS ---------------- #

@app.route("/savings")
def savings():

    savings = Saving.query.all()

    return render_template("savings.html", savings=savings)


@app.route("/add_saving", methods=["POST"])
def add_saving():

    saving = Saving(
        goal_name=request.form["goal_name"],
        target_amount=float(request.form["target_amount"]),
        saved_amount=float(request.form["saved_amount"])
    )

    db.session.add(saving)
    db.session.commit()

    flash("Saving Goal Added Successfully")

    return redirect(url_for("savings"))


# ---------------- PIE CHART ---------------- #

@app.route("/pie_chart")
def pie_chart():

    income = sum(i.amount for i in Income.query.all())
    expense = sum(e.amount for e in Expense.query.all())

    plt.figure(figsize=(5,5))
    plt.pie(
        [income, expense],
        labels=["Income", "Expense"],
        autopct="%1.1f%%"
    )

    chart_path = os.path.join("static", "pie_chart.png")
    plt.savefig(chart_path)
    plt.close()

    return redirect(url_for("reports"))


# ---------------- BAR CHART ---------------- #

@app.route("/bar_chart")
def bar_chart():

    income = sum(i.amount for i in Income.query.all())
    expense = sum(e.amount for e in Expense.query.all())

    plt.figure(figsize=(5,5))
    plt.bar(["Income", "Expense"], [income, expense])

    chart_path = os.path.join("static", "bar_chart.png")
    plt.savefig(chart_path)
    plt.close()

    return redirect(url_for("reports"))


# ---------------- LINE CHART ---------------- #

@app.route("/line_chart")
def line_chart():

    expenses = Expense.query.order_by(Expense.date).all()

    x = [e.date.strftime("%d-%m") for e in expenses]
    y = [e.amount for e in expenses]

    plt.figure(figsize=(8,4))
    plt.plot(x, y, marker="o")

    plt.xticks(rotation=45)

    chart_path = os.path.join("static", "line_chart.png")
    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()

    return redirect(url_for("reports"))


# ---------------- MONTH COMPARISON ---------------- #

@app.route("/month_comparison")
def month_comparison():

    monthly = {}

    for expense in Expense.query.all():

        month = expense.date.strftime("%B")

        monthly[month] = monthly.get(month, 0) + expense.amount

    plt.figure(figsize=(8,4))
    plt.bar(monthly.keys(), monthly.values())

    plt.xticks(rotation=45)

    chart_path = os.path.join("static", "month_chart.png")
    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()

    return redirect(url_for("reports"))


# ---------------- RUN APP ---------------- #

if __name__ == "__main__":
    app.run(debug=True)