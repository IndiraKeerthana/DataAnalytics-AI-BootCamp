from flask import Flask, render_template, request
from pathlib import Path
from contextlib import closing
import sqlite3
from datetime import datetime
import ollama

app = Flask(__name__, static_folder="Static", static_url_path="/static")
app.config["DATABASE"] = str(Path(__file__).with_name("complaints.db"))


# Open a scoped SQLite connection for each operation.
def create_database():
    with closing(sqlite3.connect(app.config["DATABASE"])) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS complaints (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    complaint TEXT NOT NULL,
                    ai_reply TEXT,
                    created_at TEXT NOT NULL
                )
            """)


def save_complaint(name, email, complaint, ai_reply):
    with closing(sqlite3.connect(app.config["DATABASE"])) as conn:
        with conn:
            conn.execute("""
                INSERT INTO complaints (name, email, complaint, ai_reply, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (name, email, complaint, ai_reply, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))


def get_all_complaints():
    with closing(sqlite3.connect(app.config["DATABASE"])) as conn:
        return conn.execute("""
            SELECT id, name, email, complaint, ai_reply, created_at
            FROM complaints ORDER BY id DESC
        """).fetchall()


# Function to generate AI reply using Ollama
def generate_ai_reply(name, email, complaint):
    # 1. Create prompt
    prompt = f"""
You are a professional customer support assistant.

Create a polite complaint response email using the details below:

Name: {name}
Email: {email}
Complaint: {complaint}

Format the response exactly like this:

Subject: Response Regarding Your Complaint

Dear {name},

We apologize for the inconvenience caused. We understand your concern regarding the issue mentioned in your complaint.

Our support team will review the matter and get back to you shortly.

Thank you for your patience.

Regards,  
Customer Support Team
"""

    # 2. Send request to Ollama
    response = ollama.chat(
        model="qwen2.5:3b",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    # 3. Extract AI response text
    ai_reply = response["message"]["content"]

    # 4. Return reply
    return ai_reply


# Main route
@app.route("/", methods=["GET", "POST"])
def home():
    create_database()
    ai_reply = ""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        complaint = request.form.get("complaint", "").strip()
        if not name or "@" not in email or not complaint:
            return render_template("index.html", ai_reply="", complaints=get_all_complaints(),
                                   error="Please complete all complaint fields."), 400
        try:
            ai_reply = generate_ai_reply(name, email, complaint)
            if not isinstance(ai_reply, str) or not ai_reply.strip():
                raise ValueError("Empty AI response")
        except Exception:
            app.logger.warning("Local AI service unavailable")
            return render_template("index.html", ai_reply="", complaints=get_all_complaints(),
                                   error="The local AI service is unavailable. Please try again."), 503
        save_complaint(name, email, complaint, ai_reply)

    complaints = get_all_complaints()

    return render_template(
        "index.html",
        ai_reply=ai_reply,
        complaints=complaints
    )


# Run the app
if __name__ == "__main__":
    create_database()
    app.run()
