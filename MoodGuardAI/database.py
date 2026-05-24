# database.py

import sqlite3
from datetime import datetime

conn = sqlite3.connect("mood_tracker.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    age INTEGER,
    role TEXT DEFAULT 'patient',
    created_at TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS mood_records (
    mood_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    date_time TEXT,
    mood TEXT,
    custom_text TEXT,
    quiz_score REAL,
    FOREIGN KEY(user_id) REFERENCES users(user_id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS consultations (
    consult_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    doctor_name TEXT,
    consultation_note TEXT,
    consult_date TEXT,
    FOREIGN KEY(user_id) REFERENCES users(user_id)
)
""")

conn.commit()


def save_user(username, password, age, role="patient"):
    try:
        cursor.execute("""
        INSERT INTO users
        (username, password, age, role, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, (
            username,
            password,
            age,
            role,
            str(datetime.now())
        ))

        conn.commit()

        return True

    except sqlite3.IntegrityError:
        return False


def check_user(username, password):
    cursor.execute("""
    SELECT * FROM users
    WHERE username=? AND password=?
    """, (username, password))

    user = cursor.fetchone()

    if user:
        return True

    return False


def get_user_id(username):
    cursor.execute("""
    SELECT user_id
    FROM users
    WHERE username=?
    """, (username,))

    data = cursor.fetchone()

    if data:
        return data[0]

    return None


def get_user_age(username):
    cursor.execute("""
    SELECT age
    FROM users
    WHERE username=?
    """, (username,))

    data = cursor.fetchone()

    if data:
        return data[0]

    return "N/A"


def save_mood(username, mood, custom_text, quiz_score):
    user_id = get_user_id(username)

    cursor.execute("""
    INSERT INTO mood_records
    (user_id, date_time, mood, custom_text, quiz_score)
    VALUES (?, ?, ?, ?, ?)
    """, (
        user_id,
        str(datetime.now()),
        mood,
        custom_text,
        quiz_score
    ))

    conn.commit()


def load_moods(username):
    user_id = get_user_id(username)

    cursor.execute("""
    SELECT date_time, mood, custom_text
    FROM mood_records
    WHERE user_id=?
    ORDER BY date_time DESC
    """, (user_id,))

    return cursor.fetchall()


def add_consultation(username, doctor_name, note):
    user_id = get_user_id(username)

    cursor.execute("""
    INSERT INTO consultations
    (user_id, doctor_name, consultation_note, consult_date)
    VALUES (?, ?, ?, ?)
    """, (
        user_id,
        doctor_name,
        note,
        str(datetime.now())
    ))

    conn.commit()


def get_consultations(username):
    user_id = get_user_id(username)

    cursor.execute("""
    SELECT doctor_name,
           consultation_note,
           consult_date
    FROM consultations
    WHERE user_id=?
    ORDER BY consult_date DESC
    """, (user_id,))

    return cursor.fetchall()


def check_7_day_sad(username):
    user_id = get_user_id(username)

    cursor.execute("""
    SELECT mood
    FROM mood_records
    WHERE user_id=?
    ORDER BY date_time DESC
    LIMIT 7
    """, (user_id,))

    moods = cursor.fetchall()

    mood_list = [m[0] for m in moods]

    if len(mood_list) == 7 and all(m == "Sad" for m in mood_list):
        return True

    return False

if __name__ == "__main__": 
    username = input("Enter username: ") 
    print(load_moods(username)) 
    print(get_consultations(username))