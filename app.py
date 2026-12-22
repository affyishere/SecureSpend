from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)

from flask_wtf.csrf import CSRFProtect

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from config import get_db_connection
from dotenv import load_dotenv
from datetime import datetime
import os
import re
load_dotenv(override=True)

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
csrf = CSRFProtect(app)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False
)

@app.errorhandler(404)
def page_not_found(error):
    return "404 - Page not found.", 404


@app.errorhandler(500)
def internal_server_error(error):
    app.logger.error("Internal server error: %s", error)
    return "500 - Something went wrong. Please try again later.", 500

# HOME / LOGIN PAGE
@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = None

        try:
            connection = get_db_connection()

            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM users WHERE email = %s",
                    (email,)
                )

                user = cursor.fetchone()

            if user and check_password_hash(
                user["password_hash"], password
            ):
                session.clear()
                session["user_id"] = user["user_id"]
                session["user_name"] = user["name"]

                return redirect(url_for("dashboard"))

            flash("Invalid email or password.")

        except Exception as error:
            app.logger.exception("Login processing failed")
            flash("Something went wrong. Please try again.")

        finally:
            if connection:
                connection.close()

    return render_template("login.html")


# REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("All fields are required.")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("register"))

        connection = None

        try:
            connection = get_db_connection()

            with connection.cursor() as cursor:

                cursor.execute(
                    "SELECT user_id FROM users WHERE email = %s",
                    (email,)
                )

                if cursor.fetchone():
                    flash("Email is already registered.")
                    return redirect(url_for("register"))

                password_hash = generate_password_hash(password)

                cursor.execute(
                    """INSERT INTO users
                    (name, email, password_hash)
                    VALUES (%s, %s, %s)""",
                    (name, email, password_hash)
                )

                connection.commit()

            flash("Account created successfully! Please log in.")
            return redirect(url_for("home"))

        except Exception as error:
            if connection:
                connection.rollback()

            print("Registration error:", error)
            flash("Registration failed. Please try again.")

        finally:
            if connection:
                connection.close()

    return render_template("register.html")


# PROTECTED DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        flash("Please log in first.")
        return redirect(url_for("home"))

    user_id = session["user_id"]
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            # Calculate total income
            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0) AS total_income
                FROM income
                WHERE user_id = %s
            """, (user_id,))

            total_income = cursor.fetchone()["total_income"]

            # Calculate total expenses
            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0) AS total_expenses
                FROM expenses
                WHERE user_id = %s
            """, (user_id,))

            total_expenses = cursor.fetchone()["total_expenses"]

            # Calculate available balance
            balance = total_income - total_expenses

            # Get recent transactions
            cursor.execute("""
                SELECT
                    'Income' AS transaction_type,
                    amount,
                    category,
                    description,
                    income_date AS transaction_date,
                    created_at
                FROM income
                WHERE user_id = %s

                UNION ALL

                SELECT
                    'Expense' AS transaction_type,
                    amount,
                    category,
                    description,
                    expense_date AS transaction_date,
                    created_at
                FROM expenses
                WHERE user_id = %s

                ORDER BY transaction_date DESC, created_at DESC
                LIMIT 5
            """, (user_id, user_id))

            recent_transactions = cursor.fetchall()

        return render_template(
            "dashboard.html",
            name=session["user_name"],
            total_income=total_income,
            total_expenses=total_expenses,
            balance=balance,
            recent_transactions=recent_transactions
        )

    finally:
        connection.close()
# EDIT INCOME
@app.route("/income/edit/<int:income_id>", methods=["GET", "POST"])
def edit_income(income_id):

    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = get_db_connection()
    user_id = session["user_id"]

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT * FROM income
                WHERE income_id = %s AND user_id = %s
            """, (income_id, user_id))

            income_record = cursor.fetchone()

            if not income_record:
                flash("Income record not found.")
                return redirect(url_for("income"))

            if request.method == "POST":
                amount = request.form.get("amount", "").strip()
                category = request.form.get("category", "").strip()
                description = request.form.get("description", "").strip()
                income_date = request.form.get("income_date", "").strip()

                try:
                    amount = float(amount)

                    if amount <= 0 or not category or not income_date:
                        raise ValueError

                except ValueError:
                    flash("Enter a valid amount, category and date.")
                    return render_template(
                        "edit_income.html", income=income_record
                    )

                cursor.execute("""
                    UPDATE income
                    SET amount = %s, category = %s,
                        description = %s, income_date = %s
                    WHERE income_id = %s AND user_id = %s
                """, (
                    amount, category, description,
                    income_date, income_id, user_id
                ))

                connection.commit()
                flash("Income updated successfully.")
                return redirect(url_for("income"))

        return render_template("edit_income.html", income=income_record)

    finally:
        connection.close()


# DELETE INCOME
@app.route("/income/delete/<int:income_id>", methods=["POST"])
def delete_income(income_id):

    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                DELETE FROM income
                WHERE income_id = %s AND user_id = %s
            """, (income_id, session["user_id"]))

        connection.commit()
        flash("Income deleted successfully.")

    finally:
        connection.close()

    return redirect(url_for("income"))


# EDIT EXPENSE
@app.route("/expenses/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):

    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = get_db_connection()
    user_id = session["user_id"]

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT * FROM expenses
                WHERE expense_id = %s AND user_id = %s
            """, (expense_id, user_id))

            expense_record = cursor.fetchone()

            if not expense_record:
                flash("Expense record not found.")
                return redirect(url_for("expenses"))

            if request.method == "POST":
                amount = request.form.get("amount", "").strip()
                category = request.form.get("category", "").strip()
                description = request.form.get("description", "").strip()
                expense_date = request.form.get("expense_date", "").strip()

                try:
                    amount = float(amount)

                    if amount <= 0 or not category or not expense_date:
                        raise ValueError

                except ValueError:
                    flash("Enter a valid amount, category and date.")
                    return render_template(
                        "edit_expense.html", expense=expense_record
                    )
                cursor.execute("""
                    UPDATE expenses
                    SET amount = %s, category = %s,
                        description = %s, expense_date = %s
                    WHERE expense_id = %s AND user_id = %s
                """, (
                    amount, category, description,
                    expense_date, expense_id, user_id
                ))

                connection.commit()
                flash("Expense updated successfully.")
                return redirect(url_for("expenses"))

        return render_template("edit_expense.html", expense=expense_record)

    finally:
        connection.close()


# DELETE EXPENSE
@app.route("/expenses/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):

    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                DELETE FROM expenses
                WHERE expense_id = %s AND user_id = %s
            """, (expense_id, session["user_id"]))

        connection.commit()
        flash("Expense deleted successfully.")

    finally:
        connection.close()

    return redirect(url_for("expenses"))

# LOGOUT
@app.route("/logout")
def logout():

    session.clear()
    flash("You have logged out successfully.")

    return redirect(url_for("home"))

# INCOME MODULE
@app.route("/income", methods=["GET", "POST"])
def income():

    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = None

    try:
        connection = get_db_connection()

        if request.method == "POST":

            amount = request.form.get("amount", "")
            category = request.form.get("category", "").strip()
            description = request.form.get("description", "").strip()
            income_date = request.form.get("income_date", "")

            try:
                amount = float(amount)
                if amount <= 0:
                    raise ValueError
            except ValueError:
                flash("Enter a valid amount greater than zero.")
                return redirect(url_for("income"))

            from datetime import datetime

            if not category or not income_date:
                flash("Category and date are required.")
                return redirect(url_for("income"))

            try:
                datetime.strptime(income_date, "%Y-%m-%d")
            except ValueError:
                flash("Enter a valid income date.")
                return redirect(url_for("income"))

            if len(category) > 100:
                flash("Category cannot exceed 100 characters.")
                return redirect(url_for("income"))

            if len(description) > 255:
                flash("Description cannot exceed 255 characters.")
                return redirect(url_for("income"))
            
            if len(description) > 255:
                flash("Description cannot exceed 255 characters.")
                return redirect(url_for("income"))
            try:
                datetime.strptime(income_date, "%Y-%m-%d")
            except ValueError:
                flash("Enter a valid income date.")
                return redirect(url_for("income"))

            with connection.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO income
                    (user_id, amount, category, description, income_date)
                    VALUES (%s, %s, %s, %s, %s)""",
                    (
                        session["user_id"],
                        amount,
                        category,
                        description,
                        income_date
                    )
                )

                connection.commit()

            flash("Income added successfully!")
            return redirect(url_for("income"))

        with connection.cursor() as cursor:
            cursor.execute(
                """SELECT * FROM income
                WHERE user_id = %s
                ORDER BY income_date DESC, income_id DESC""",
                (session["user_id"],)
            )

            records = cursor.fetchall()

        return render_template("income.html", records=records)

    except Exception as error:
        if connection:
            connection.rollback()

        print("Income error:", error)
        flash("Unable to process income.")

        return redirect(url_for("dashboard"))

    finally:
        if connection:
            connection.close()


# EXPENSE MODULE
@app.route("/expenses", methods=["GET", "POST"])
def expenses():

    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = None

    try:
        connection = get_db_connection()

        if request.method == "POST":

            amount = request.form.get("amount", "")
            category = request.form.get("category", "").strip()
            description = request.form.get("description", "").strip()
            expense_date = request.form.get("expense_date", "")

            try:
                amount = float(amount)

                if not (0 < amount <= 99999999.99):
                    raise ValueError

                if not amount < float("inf"):
                    raise ValueError

            except (ValueError, TypeError):
                flash("Enter a valid amount greater than zero.")
                return redirect(url_for("income"))

            if not category or not expense_date:
                flash("Category and date are required.")
                return redirect(url_for("expenses"))

            try:
                datetime.strptime(expense_date, "%Y-%m-%d")
            except ValueError:
                flash("Enter a valid expense date.")
                return redirect(url_for("expenses"))

            if len(category) > 100:
                flash("Category cannot exceed 100 characters.")
                return redirect(url_for("expenses"))

            if len(description) > 255:
                flash("Description cannot exceed 255 characters.")
                return redirect(url_for("expenses"))

            with connection.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO expenses
                    (user_id, amount, category, description, expense_date)
                    VALUES (%s, %s, %s, %s, %s)""",
                    (
                        session["user_id"],
                        amount,
                        category,
                        description,
                        expense_date
                    )
                )

                connection.commit()

            flash("Expense added successfully!")
            return redirect(url_for("expenses"))

        with connection.cursor() as cursor:
            cursor.execute(
                """SELECT * FROM expenses
                WHERE user_id = %s
                ORDER BY expense_date DESC, expense_id DESC""",
                (session["user_id"],)
            )
            records = cursor.fetchall()

        return render_template("expenses.html", records=records)

    except Exception as error:
        if connection:
            connection.rollback()

        app.logger.exception("Expense processing failed")
        flash("Unable to process expense.")

        return redirect(url_for("dashboard"))

    finally:
        if connection:
            connection.close()

@app.route("/account", methods=["GET", "POST"])
def account():

    if "user_id" not in session:
        flash("Please log in first.")
        return redirect(url_for("home"))

    user_id = session["user_id"]
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            if request.method == "POST":

                name = request.form.get("name", "").strip()
                email = request.form.get("email", "").strip().lower()

                if not name or not email:
                    flash("Name and email are required.")

                elif len(name) > 100:
                    flash("Name cannot exceed 100 characters.")

                elif len(email) > 150:
                    flash("Email cannot exceed 150 characters.")

                elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
                    flash("Enter a valid email address.")

                else:
                    cursor.execute("""
                        SELECT user_id FROM users
                        WHERE email = %s AND user_id != %s
                    """, (email, user_id))

                    existing_user = cursor.fetchone()

                    if existing_user:
                        flash("This email is already registered.")

                    else:
                        cursor.execute("""
                            UPDATE users
                            SET name = %s, email = %s
                            WHERE user_id = %s
                        """, (name, email, user_id))

                        connection.commit()

                        session["user_name"] = name

                        flash("Profile updated successfully.")

            cursor.execute("""
                SELECT user_id, name, email, created_at
                FROM users
                WHERE user_id = %s
            """, (user_id,))

            user = cursor.fetchone()

        return render_template("account.html", user=user)

    finally:
        connection.close()

    @app.route("/change-password", methods=["GET", "POST"])
    def change_password():

        if "user_id" not in session:
         flash("Please log in first.")
        return redirect(url_for("home"))

        if request.method == "POST":

            current_password = request.form.get("current_password", "")
            new_password = request.form.get("new_password", "")
            confirm_password = request.form.get("confirm_password", "")

            connection = get_db_connection()

        try:
            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT password_hash FROM users
                    WHERE user_id = %s
                """, (session["user_id"],))

                user = cursor.fetchone()

                if not user:
                    flash("User account not found.")
                    return redirect(url_for("home"))

                elif not check_password_hash(
                    user["password_hash"], current_password
                ):
                    flash("Current password is incorrect.")

                elif len(new_password) < 8:
                    flash("New password must contain at least 8 characters.")

                elif len(new_password) > 128:
                    flash("Password cannot exceed 128 characters.")

                elif new_password != confirm_password:
                    flash("New passwords do not match.")

                else:
                    new_hash = generate_password_hash(new_password)

                    cursor.execute("""
                        UPDATE users
                        SET password_hash = %s
                        WHERE user_id = %s
                    """, (new_hash, session["user_id"]))

                    connection.commit()

                    flash("Password changed successfully!")
                    return redirect(url_for("account"))

        finally:
            connection.close()

    return render_template("change_password.html")

@app.route("/settings")
def settings():

    if "user_id" not in session:
        flash("Please log in first.")
        return redirect(url_for("home"))

    return render_template(
        "settings.html",
        name=session["user_name"]
    )
@app.route("/analytics")
def analytics():
    if "user_id" not in session:
        flash("Please log in first.")
        return redirect(url_for("home"))

    connection = get_db_connection()
    cursor = connection.cursor()

    # Monthly income
    cursor.execute("""
        SELECT
            DATE_FORMAT(income_date, '%%Y-%%m') AS month,
            SUM(amount) AS total
        FROM income
        WHERE user_id = %s
        GROUP BY DATE_FORMAT(income_date, '%%Y-%%m')
        ORDER BY month
    """, (session["user_id"],))

    monthly_income = cursor.fetchall()

    monthly_income = [
        {
            "month": item["month"],
            "total": float(item["total"])
        }
        for item in monthly_income
    ]

    # Monthly expenses
    cursor.execute("""
        SELECT
            DATE_FORMAT(expense_date, '%%Y-%%m') AS month,
            SUM(amount) AS total
        FROM expenses
        WHERE user_id = %s
        GROUP BY DATE_FORMAT(expense_date, '%%Y-%%m')
        ORDER BY month
    """, (session["user_id"],))

    monthly_expenses = cursor.fetchall()

    monthly_expenses = [
        {
            "month": item["month"],
            "total": float(item["total"])
        }
        for item in monthly_expenses
    ]

# Expense category breakdown
    cursor.execute("""
        SELECT category, SUM(amount) AS total
        FROM expenses
        WHERE user_id = %s
        GROUP BY category
        ORDER BY total DESC
    """, (session["user_id"],))

    category_expenses = cursor.fetchall()

    category_expenses = [
        {
            "category": item["category"],
            "total": float(item["total"])
        }
        for item in category_expenses
    ]

    # Overall financial summary
    total_income = sum(item["total"] for item in monthly_income)
    total_expenses = sum(item["total"] for item in monthly_expenses)
    balance = total_income - total_expenses

    cursor.close()
    connection.close()

    return render_template(
        "analytics.html",
        name=session["user_name"],
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        category_expenses=category_expenses,
        total_income=total_income,
        total_expenses=total_expenses,
        balance=balance
    )
if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=debug_mode
    )