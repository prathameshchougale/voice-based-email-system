import sqlite3
import re
import bcrypt
from tkinter import *
from .voice import talk

def hash_password(password: str) -> bytes:
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def verify_password(password: str, hashed: bytes) -> bool:
    """Verify a plain password against its hash."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed)

def email_exists_in_db(email):
    """Check if email already exists in the database."""
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def register_user(
    username, password, email, age, gender,
    username_entry, password_entry, email_entry, age_entry,
    register_screen, show_message_func  # ← Accepts the helper from main.py
):
    username_info = username.get()
    password_info = password.get()
    email_info = email.get()
    age_info = age.get()
    gender_info = gender.get()

    # Validation: All fields required
    if not username_info or not password_info or not email_info or not age_info:
        talk('Please fill all the fields.')
        show_message_func(register_screen, "Please fill all the fields.", "red")
        return

    # Validation: Age must be a number
    try:
        int(age_info)
    except ValueError:
        talk('Invalid age. Please enter a valid number.')
        show_message_func(register_screen, "Invalid age. Please enter a valid age.", "red")
        return

    # Validation: Email uniqueness
    if email_exists_in_db(email_info):
        talk('Email ID already exists. Please enter a different email.')
        show_message_func(register_screen, "Email ID already exists. Please enter a different email.", "red")
        return

    # Validation: Password format (alphanumeric, 6+ characters)
    if not re.match(r'^\w{6,50}$', password_info):
        talk('Invalid password. Please enter a password with 6 or more alphanumeric characters.')
        show_message_func(register_screen, "Invalid password. Please enter a 6+ character password.", "red")
        return

    # Validation: Email format
    if not re.match(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$', email_info):
        talk('Invalid email address. Please enter a valid email.')
        show_message_func(register_screen, "Invalid email address. Please enter a valid email.", "red")
        return

    # Validation: Gender must be selected
    if not gender_info or gender_info == "":
        talk("Please select a valid gender.")
        show_message_func(register_screen, "Please select a gender.", "red")
        return

    # Save to database
    try:
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        hashed_pw = hash_password(password_info)
        cursor.execute('''
            INSERT INTO users (username, password, email, age, gender)
            VALUES (?, ?, ?, ?, ?)
        ''', (username_info, hashed_pw, email_info, int(age_info), gender_info))
        conn.commit()
        conn.close()

        # Clear input fields
        username_entry.delete(0, END)
        password_entry.delete(0, END)
        email_entry.delete(0, END)
        age_entry.delete(0, END)

        talk('Registration successful.')
        print('kkkk')
        show_message_func(register_screen, "Registration Successful", "green")

    except sqlite3.IntegrityError:
        talk('Username already exists.')
        show_message_func(register_screen, "Username already exists.", "red")

def verify_login_credentials(username, password):
    """
    Verify login credentials.
    Returns: (success: bool, email: str or None)
    """
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute("SELECT password, email FROM users WHERE username = ?", (username,))
    result = cursor.fetchone()
    conn.close()

    if result:
        stored_hash, email = result
        if verify_password(password, stored_hash):
            return True, email
    return False, None

def talk(text):
    """Speak text without importing voice.py (prevents circular dependency)"""
    import pyttsx3
    engine = pyttsx3.init()
    # Optional: improve voice quality
    engine.setProperty('rate', 180)
    engine.setProperty('volume', 0.9)
    engine.say(text)
    engine.runAndWait()