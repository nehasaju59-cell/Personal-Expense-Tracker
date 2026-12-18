from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
from datetime import date

app = Flask(__name__)

DATABASE = "database/expenses.db"

os.makedirs("database", exist_ok=True)


# Database connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database tables
def create_tables():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budget (
            id INTEGER PRIMARY KEY,
            amount REAL NOT NULL
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO budget (id, amount)
        VALUES (1, 0)
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def index():

    conn = get_db()
    cursor = conn.cursor()

    current_month = date.today().strftime("%Y-%m")

    # Monthly expenses
    cursor.execute("""
        SELECT SUM(amount) AS total
        FROM expenses
        WHERE date LIKE ?
    """, (current_month + "%",))

    result = cursor.fetchone()
    total_expenses = result["total"] or 0

    # Monthly budget
    cursor.execute("SELECT amount FROM budget WHERE id = 1")
    budget_result = cursor.fetchone()

    monthly_budget = budget_result["amount"]

    remaining_balance = monthly_budget - total_expenses

    # Recent transactions
    cursor.execute("""
        SELECT * FROM expenses
        ORDER BY date DESC, id DESC
    """)

    transactions = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        total_expenses=total_expenses,
        monthly_budget=monthly_budget,
        remaining_balance=remaining_balance,
        transactions=transactions
    )


# Add expense
@app.route("/add_expense", methods=["POST"])
def add_expense():

    title = request.form["title"]
    amount = float(request.form["amount"])
    category = request.form["category"]
    expense_date = request.form["date"]

    if amount <= 0:
        return redirect(url_for("index"))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses (title, amount, category, date)
        VALUES (?, ?, ?, ?)
    """, (title, amount, category, expense_date))

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


# Set monthly budget
@app.route("/set_budget", methods=["POST"])
def set_budget():

    amount = float(request.form["budget"])

    if amount < 0:
        return redirect(url_for("index"))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE budget
        SET amount = ?
        WHERE id = 1
    """, (amount,))

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


# Delete expense
@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


create_tables()


if __name__ == "__main__":
    app.run(debug=True)