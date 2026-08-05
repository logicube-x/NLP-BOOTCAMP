"""
Banking Customer Support Chatbot - Core NLP Engine
----------------------------------------------------
Approach used (matches project brief):
1. Intent Classification  -> each user message is matched to an "intent" (topic)
2. TF-IDF                 -> converts text into numeric vectors based on word importance
3. Cosine Similarity      -> measures how close the user's question is to known questions
4. Rule-based responses   -> once intent is found, a pre-written accurate answer is returned

Why this approach (instead of a big LLM)?
- Fully explainable: you can always see WHY a question matched an answer
- No internet/API needed, runs instantly and for free
- Perfect for a fixed domain like banking FAQs where answers must be precise & consistent
"""

import json
import random
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class BankingChatbot:
    def __init__(self, intents_path="intents.json", confidence_threshold=0.28):
        self.confidence_threshold = confidence_threshold
        self._load_intents(intents_path)
        self._build_model()

    # ---------- Setup ----------

    def _load_intents(self, path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.intents = data["intents"]

        # Flatten: every training sentence maps to its intent tag
        self.all_patterns = []
        self.pattern_tags = []
        for intent in self.intents:
            for pattern in intent["patterns"]:
                self.all_patterns.append(self._clean(pattern))
                self.pattern_tags.append(intent["tag"])

    def _build_model(self):
        # TF-IDF turns every sentence into a vector of word-importance scores
        self.vectorizer = TfidfVectorizer()
        self.pattern_vectors = self.vectorizer.fit_transform(self.all_patterns)

    # ---------- Helpers ----------

    @staticmethod
    def _clean(text):
        text = text.lower().strip()
        text = re.sub(r"[^a-z0-9\s]", "", text)
        text = re.sub(r"\s+", " ", text)
        return text

    def _get_response_for_tag(self, tag):
        for intent in self.intents:
            if intent["tag"] == tag:
                return random.choice(intent["responses"])
        return None

    # ---------- Main entry point ----------

    def get_response(self, user_message, user=None):
        cleaned = self._clean(user_message)

        if user:

            if "balance" in cleaned:
             return {
                "response": f"Your current account balance is ₹{user['balance']:.2f}.",
                "intent": "balance",
                "confidence": 1.0
            }

        if "account number" in cleaned:
            return {
                "response": f"Your account number is {user['account']}.",
                "intent": "account_number",
                "confidence": 1.0
            }

        if "email" in cleaned:
            return {
                "response": f"Your registered email is {user['email']}.",
                "intent": "email",
                "confidence": 1.0
            }

        if "phone" in cleaned or "mobile" in cleaned:
            return {
                "response": f"Your registered phone number is {user['phone']}.",
                "intent": "phone",
                "confidence": 1.0
            }

        if "branch" in cleaned:



            return {
                "response": f"Your home branch is {user['branch']}.",
                "intent": "branch",
                "confidence": 1.0
            }

                # -----------------------------
        # Transaction Intelligence
        # -----------------------------

        transactions = user.get("transactions", [])

        if ("last transaction" in cleaned or
            "recent transaction" in cleaned):

            if not transactions:
                return {
                    "response": "You have no transactions yet.",
                    "intent": "transactions",
                    "confidence": 1.0
                }

            tx = transactions[-1]

            return {
                "response": (
                    f"Your last transaction was a {tx['type']} of "
                    f"₹{tx['amount']:.2f} with {tx['name']}. "
                    f"Remarks: {tx['remarks']}"
                ),
                "intent": "last_transaction",
                "confidence": 1.0
            }
            

        if not cleaned:
            return {
                "response": "Could you please type your banking question?",
                "intent": "empty",
                "confidence": 0.0
            }

        # Convert the user's message into the same TF-IDF vector space
        user_vector = self.vectorizer.transform([cleaned])

        # Cosine similarity compares the user's vector to every known question
        similarities = cosine_similarity(user_vector, self.pattern_vectors)[0]

        best_index = similarities.argmax()
        best_score = float(similarities[best_index])
        matched_tag = self.pattern_tags[best_index]

        if best_score < self.confidence_threshold:
            return {
                "response": (
                    "I'm not fully sure I understood that. Could you rephrase, "
                    "or try one of the quick questions below? "
                    "For urgent issues, please call our 24x7 helpline."
                ),
                "intent": "fallback",
                "confidence": round(best_score, 2)
            }

        return {
            "response": self._get_response_for_tag(matched_tag),
            "intent": matched_tag,
            "confidence": round(best_score, 2)
        }

    def list_sample_questions(self, per_intent=1):
        samples = []
        for intent in self.intents:
            if intent["tag"] in ("greeting", "goodbye", "thanks"):
                continue
            samples.append(intent["patterns"][0])
        return samples


if __name__ == "__main__":
    # Quick command-line test (optional) - run: python chatbot.py
    bot = BankingChatbot()
    print("Banking Chatbot (type 'quit' to exit)")
    while True:
        msg = input("You: ")
        if msg.lower() == "quit":
            break
        result = bot.get_response(msg)
        print(f"Bot ({result['intent']}, confidence={result['confidence']}): {result['response']}")
