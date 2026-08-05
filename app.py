import json
from flask import Flask, render_template, request, jsonify, session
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

            # Save logged-in user
            session["user"] = user

            return render_template(
                "dashboard.html",
                user=user
            )

    return "Invalid Account Number or Password"


@app.route("/assistant")
def assistant():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(force=True)
    user_message = data.get("message", "").lower()

    user = session.get("user")

    if user:

        if "balance" in user_message:
            return jsonify({
                "response": f"Your current account balance is ₹{user['balance']}.",
                "intent": "balance",
                "confidence": 1.0
            })

        elif "email" in user_message:
            return jsonify({
                "response": f"Your registered email is {user['email']}.",
                "intent": "email",
                "confidence": 1.0
            })

        elif "phone" in user_message:
            return jsonify({
                "response": f"Your registered phone number is {user['phone']}.",
                "intent": "phone",
                "confidence": 1.0
            })

        elif "branch" in user_message:
            return jsonify({
                "response": f"Your home branch is {user['branch']}.",
                "intent": "branch",
                "confidence": 1.0
            })

        elif "account" in user_message:
            return jsonify({
                "response": f"Your account number is {user['account']}.",
                "intent": "account",
                "confidence": 1.0
            })

   
    result = bot.get_response(user_message)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5000)