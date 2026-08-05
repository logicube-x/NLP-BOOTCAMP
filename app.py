import json
from flask import Flask, render_template, request, jsonify, session, redirect
from chatbot import BankingChatbot

app = Flask(__name__)
app.secret_key = "neobank123"

bot = BankingChatbot()


@app.route("/")
def home():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():

    account = request.form["account"]
    password = request.form["password"]

    with open("users.json", "r") as file:
        data = json.load(file)

    for user in data["users"]:

        if user["account"] == account and user["password"] == password:

            session["user"] = user

            return render_template(
                "dashboard.html",
                user=user
            )

    return "Invalid Account Number or Password"


@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    return render_template(
        "dashboard.html",
        user=session["user"]
    )


@app.route("/assistant")
def assistant():

    if "user" not in session:
        return redirect("/")

    return render_template("index.html")


@app.route("/transfer")
def transfer():

    if "user" not in session:
        return redirect("/")

    return render_template(
        "transfer.html",
        user=session["user"]
    )


@app.route("/transactions")
def transactions():

    if "user" not in session:
        return redirect("/")

    return render_template(
        "transactions.html",
        user=session["user"]
    )


@app.route("/cards")
def cards():

    if "user" not in session:
        return redirect("/")

    return render_template(
        "cards_loans.html",
        user=session["user"]
    )


@app.route("/toggle_card", methods=["POST"])
def toggle_card():

    if "user" not in session:
        return redirect("/")

    card_type = request.form["card"]

    with open("users.json", "r") as file:
        data = json.load(file)

    for user in data["users"]:

        if user["account"] == session["user"]["account"]:

            if "cards" not in user:

                user["cards"] = {
                    "debit": "Active",
                    "credit": "Active"
                }

            if user["cards"][card_type] == "Active":
                user["cards"][card_type] = "Blocked"
            else:
                user["cards"][card_type] = "Active"

            session["user"] = user
            break

    with open("users.json", "w") as file:
        json.dump(data, file, indent=4)

    return redirect("/cards")


@app.route("/apply_loan", methods=["POST"])
def apply_loan():

    if "user" not in session:
        return redirect("/")

    loan = request.form["loan"]

    with open("users.json", "r") as file:
        data = json.load(file)

    for user in data["users"]:

        if user["account"] == session["user"]["account"]:

            if "loan_requests" not in user:
                user["loan_requests"] = []

            user["loan_requests"].append({
                "loan": loan,
                "status": "Pending"
            })

            session["user"] = user
            break

    with open("users.json", "w") as file:
        json.dump(data, file, indent=4)

    return redirect("/cards")


@app.route("/get_receiver/<account>")
def get_receiver(account):

    with open("users.json", "r") as file:
        data = json.load(file)

    for user in data["users"]:

        if user["account"] == account:

            return jsonify({
                "found": True,
                "name": user["name"]
            })

    return jsonify({
        "found": False
    })


@app.route("/transfer_money", methods=["POST"])
def transfer_money():

    if "user" not in session:
        return redirect("/")

    receiver_account = request.form["receiver"]
    amount = float(request.form["amount"])
    remarks = request.form.get("remarks", "")

    with open("users.json", "r") as file:
        data = json.load(file)

    sender = None
    receiver = None

    for user in data["users"]:

        if "transactions" not in user:
            user["transactions"] = []

        if user["account"] == session["user"]["account"]:
            sender = user

        if user["account"] == receiver_account:
            receiver = user

    if receiver is None:
        return "Receiver account not found."

    if sender["account"] == receiver["account"]:
        return "You cannot transfer money to your own account."

    if amount <= 0:
        return "Invalid amount."

    if sender["balance"] < amount:
        return "Insufficient Balance."

    sender["balance"] -= amount
    receiver["balance"] += amount

    sender["transactions"].append({
        "type": "Debit",
        "name": receiver["name"],
        "amount": amount,
        "remarks": remarks
    })

    receiver["transactions"].append({
        "type": "Credit",
        "name": sender["name"],
        "amount": amount,
        "remarks": remarks
    })

    with open("users.json", "w") as file:
        json.dump(data, file, indent=4)

    session["user"] = sender

    return render_template(
        "dashboard.html",
        user=sender
    )


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(force=True)
    user_message = data.get("message", "")

    result = bot.get_response(
    user_message,
    session.get("user")
)

    return jsonify(result)


import os

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8000)),
        debug=False
    )