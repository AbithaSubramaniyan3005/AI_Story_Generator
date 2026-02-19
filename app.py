import os
import sqlite3
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from pathlib import Path
from groq import Groq

# =============================
# LOAD ENV
# =============================

env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GROQ_API_KEY")
print("Loaded API:", api_key)

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

# =============================
# INIT APP
# =============================

app = Flask(__name__)
CORS(app)

client = Groq(api_key=api_key)

DATABASE = "database.db"

# =============================
# DATABASE INIT
# =============================

def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS stories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        events TEXT,
        story TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# =============================
# ROUTES
# =============================

@app.route("/")
def home():
    return render_template("index.html")

# =============================
# STORY GENERATION
# =============================

def generate_story_with_groq(username, events, tone, output_type, length, language):

    prompt = f"""
Create a {tone} {output_type} in {language}.
Length: {length}

Username: {username}

Life Events:
{events}

Add a meaningful moral at the end.
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=800
    )

    return response.choices[0].message.content


@app.route("/generate", methods=["POST"])
def generate():

    data = request.json

    username = data.get("username", "User")
    events = data.get("events", "")
    tone = data.get("tone", "emotional")
    output_type = data.get("type", "story")
    length = data.get("length", "medium")
    language = data.get("language", "English")

    if not events.strip():
        return jsonify({"error": "Please enter life events."})

    try:
        story = generate_story_with_groq(
            username,
            events,
            tone,
            output_type,
            length,
            language
        )
    except Exception as e:
        return jsonify({"error": str(e)})

    # Save to DB
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO stories (username, events, story) VALUES (?, ?, ?)",
        (username, events, story)
    )
    conn.commit()
    conn.close()

    return jsonify({"result": story})


if __name__ == "__main__":
    app.run(debug=True)
