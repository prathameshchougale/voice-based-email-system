from tkinter import *
from tkinter import ttk
import tkinter as tk
import os
import re
import smtplib
import pyttsx3
import pyaudio
from email.message import EmailMessage

# Local modules
from .auth import register_user, verify_login_credentials
from .email_sender import get_email_info
from .voice import talk

# Global references
main_screen = None
register_screen = None
login_screen = None
email_screen = None
current_user = None  # Track logged-in user for contacts
sender = ""
password = ""

# ------------------ Helper: Auto-close message ------------------
def show_message(parent, text, color="green"):
    """Show a temporary message that safely auto-deletes after 3 seconds."""
    label = Label(parent, text=text, fg=color, font=("calibri bold", 11))
    label.pack()
    
    def safe_destroy():
        try:
            # Only destroy if the label (and its window) still exist
            if label.winfo_exists():
                label.destroy()
        except:
            pass  # Ignore if already destroyed or window closed

    parent.after(3000, safe_destroy)

# ------------------ Registration Screen ------------------
def register():
    global register_screen
    if register_screen and register_screen.winfo_exists():
        return

    register_screen = Toplevel(main_screen)
    register_screen.title("Register")
    register_screen.geometry("600x650")

    username = StringVar()
    password = StringVar()
    email = StringVar()
    age = StringVar()
    selected_gender = StringVar()

    Label(register_screen, text="Please enter registration details below", font=('bold', 20, 'bold'),
          fg="black", bg='white').pack()
    Label(register_screen, text="").pack()
    talk('Please register yourself.')

    Label(register_screen, text="Username", font=("Goudy old style", 20, "bold"),
          fg='orangered', bg='white').pack()
    username_entry = Entry(register_screen, textvariable=username, font=("times new roman", 15, "bold"),
                           bg='lightgray')
    username_entry.pack()

    Label(register_screen, text="Password", font=("Goudy old style", 20, "bold"),
          fg='orangered', bg='white').pack()
    password_entry = Entry(register_screen, textvariable=password, show='*', font=("times new roman", 15, "bold"),
                           bg='lightgray')
    password_entry.pack()
    Label(register_screen, text="**please enter your email password**").pack()
    Label(register_screen, text="").pack()

    Label(register_screen, text="Email", font=("Goudy old style", 20, "bold"),
          fg='orangered', bg='white').pack()
    email_entry = Entry(register_screen, textvariable=email, font=("times new roman", 15, "bold"),
                        bg='lightgray')
    email_entry.pack()
    Label(register_screen, text="**please enter correct email id**").pack()
    Label(register_screen, text="").pack()

    Label(register_screen, text="Age", font=("Goudy old style", 20, "bold"),
          fg='orangered', bg='white').pack()
    age_entry = Entry(register_screen, textvariable=age, font=("times new roman", 15, "bold"),
                      bg='lightgray')
    age_entry.pack()

    gender_options = ["", "Male", "Female", "Other"]
    selected_gender.set(gender_options[0])
    Label(register_screen, text="Select Gender:", font=("Goudy old style", 20, "bold"),
          fg='orangered', bg='white').pack()
    gender_menu = OptionMenu(register_screen, selected_gender, *gender_options)
    gender_menu.config(font=("times new roman", 15, "bold"), bg='lightgray', width=16)
    gender_menu["menu"].config(font=("times new roman", 15), bg='white', activebackground='orangered')
    gender_menu.pack()

    Label(register_screen, text="").pack()
    Button(register_screen, text="Register",
           command=lambda: register_user(
               username, password, email, age, selected_gender,
               username_entry, password_entry, email_entry, age_entry,
               register_screen, show_message
           ),
           font=("times new roman", 15), fg="white", bg="orangered", bd=0, width=10, height=1).pack()

    Button(register_screen, text="Already have an account ?sign In", command=login,
           font=("times new roman", 12), fg="white", bg="orangered").pack(side="bottom", pady=10)

# ------------------ Login Screen ------------------
def login():
    global login_screen
    if login_screen and login_screen.winfo_exists():
        return

    login_screen = Toplevel(main_screen)
    login_screen.title("Login")
    login_screen.geometry("650x400")
    Label(login_screen, text="Please enter login details below to login", font=('blod', 20, 'bold'),
          fg="black").pack()
    Label(login_screen, text="").pack()
    talk('For using this application, please log in.')

    global username_verify, password_verify
    global username_login_entry, password_login_entry

    username_verify = StringVar()
    password_verify = StringVar()

    Label(login_screen, text="Username", font=("Goudy old style", 20, "bold"),
          fg='orangered', bg='white').pack()
    username_login_entry = Entry(login_screen, textvariable=username_verify, font=("times new roman", 15, "bold"),
                                 bg='lightgray')
    username_login_entry.pack()
    Label(login_screen, text="").pack()
    Label(login_screen, text="Password", font=("Goudy old style", 20, "bold"),
          fg='orangered', bg='white').pack()
    password_login_entry = Entry(login_screen, textvariable=password_verify, show='*',
                                 font=("times new roman", 15, "bold"),
                                 bg='lightgray')
    password_login_entry.pack()
    Label(login_screen, text="").pack()

    Button(login_screen, text="Login", command=handle_login,
           font=("times new roman", 15), fg="white", bg="orangered",
           bd=0, width=10, height=1).pack()

    Button(login_screen, text="Don't have an account ?Register", command=register,
           font=("times new roman", 12), fg="white", bg="orangered").pack(side="bottom", pady=10)

# ------------------ Handle Login ------------------
def handle_login():
    username1 = username_verify.get()
    password1 = password_verify.get()
    username_login_entry.delete(0, END)
    password_login_entry.delete(0, END)

    if not username1 or not password1:
        talk("Please enter both username and password.")
        show_message(login_screen, "Please enter both fields.", "red")
        return

    success, email = verify_login_credentials(username1, password1)
    if success:
        global current_user, sender, password
        current_user = username1
        sender = email
        password = password1
        talk("Login successful.")
        show_message(login_screen, "Login Success", "green")
        login_screen.destroy()
        main_screen.destroy()
        email_page()
    else:
        talk("Invalid username or password.")
        show_message(login_screen, "Invalid credentials", "red")

# ------------------ Email Main Page ------------------
def email_page():
    global email_screen
    email_screen = Tk()
    email_screen.title("****** Email Main Menu *******")
    email_screen.geometry('550x700')
    email_screen['bg'] = 'gray38'

    Label(email_screen, text="Email virtual assistant", bg="gold1", width="350", height="5",
          font=("bold", 20, "bold")).pack()
    Label(email_screen, text="Select Your Choice", width="25", height=3, font=("arial black", 15)).pack()
    Label(email_screen, text="").pack()
    Button(email_screen, text="Manage contact list", font=("arial black", 12), height="2", width="20",
           command=lambda: manage_contact(current_user)).pack()
    Label(email_screen, text="").pack()
    Button(email_screen, text="Send Mail", font=("arial black", 12), height="1", width="20",
           command=lambda: get_email_info(current_user)).pack()
    Label(email_screen, text="").pack()
    Button(email_screen, text="HELP", font=("arial black", 12), height="1", width="20", command=help_page).pack()
    Label(email_screen, text="").pack()
    Button(email_screen, text="Logout", font=("arial black", 12), height="1", width="20", command=exit_app).pack()
    Label(email_screen, text="").pack()

# ------------------ Manage Contact ------------------
def manage_contact(username):
    mge_screen = Toplevel()
    mge_screen.title("****** Manage Contact *******")
    mge_screen.geometry("600x650")
    mge_screen['bg'] = 'white'  # Match registration background

    # Header
    Label(mge_screen, text="Create Manage Email ID", 
          font=('bold', 20, 'bold'), fg="black", bg='white').pack(pady=10)
    Label(mge_screen, text="").pack()

    # Load and display existing contacts
    from .contacts import get_contacts
    contacts = get_contacts(username)
    
    if contacts:
        Label(mge_screen, text="Your Saved Contacts:", 
              font=("Goudy old style", 16, "bold"), fg='orangered', bg='white').pack()
        for name, email in contacts.items():
            Label(mge_screen, text=f"• {name.capitalize()} - {email}", 
                  font=("times new roman", 12), bg='white').pack()
        Label(mge_screen, text="").pack()
    else:
        Label(mge_screen, text="No contacts saved yet.", 
              font=("Goudy old style", 14), fg='gray', bg='white').pack()
        Label(mge_screen, text="").pack()

    # --- Add New Contact Section ---
    Label(mge_screen, text="Add New Contact", 
          font=('bold', 18, 'bold'), fg="black", bg='white').pack(pady=10)

    # Name
    Label(mge_screen, text="Contact Name", 
          font=("Goudy old style", 20, "bold"), fg='orangered', bg='white').pack()
    name_entry = Entry(mge_screen, font=("times new roman", 15, "bold"), bg='lightgray')
    name_entry.pack()

    # Email
    Label(mge_screen, text="Email Address", 
          font=("Goudy old style", 20, "bold"), fg='orangered', bg='white').pack()
    email_entry = Entry(mge_screen, font=("times new roman", 15, "bold"), bg='lightgray')
    email_entry.pack()

    Label(mge_screen, text="").pack()

    # Add Button
    def add_btn():
        name = name_entry.get().strip()
        email = email_entry.get().strip()
        if name and email:
            from .contacts import add_contact
            if add_contact(username, name, email):
                talk(f"Contact {name} added successfully!")
                # Refresh the screen
                mge_screen.destroy()
                manage_contact(username)
            else:
                talk("Failed to add contact. Email may be invalid.")
        else:
            talk("Please enter both name and email.")

    Button(mge_screen, text="ADD CONTACT", 
           command=add_btn,
           font=("times new roman", 15), fg="white", bg="orangered", 
           bd=0, width=15, height=1).pack()

    # Back Button (styled)
    Button(mge_screen, text="Back", 
           command=mge_screen.destroy,
           font=("times new roman", 12), fg="white", bg="orangered").pack(side="bottom", pady=10)

    mge_screen.mainloop()

# ------------------ Email Sending ------------------
def send_now():
    if current_user:
        get_email_info(current_user)
    else:
        talk("Please log in first.")

def help_page():
    help_screen = Tk()
    help_screen.title("Help Center")
    help_screen.geometry('400x300')
    help_screen['bg'] = '#ffbf00'
    Label(help_screen, text="Help center", bg="grey", width="400", height="5",
          font=("Calibri", 13)).pack()
    talk('How can I help you?')
    Label(help_screen, text="FOR ANY QUERY CONTACT: +1234567890", font=("Calibri", 13)).pack()
    Label(help_screen, text="EMAIL: emailvirtualassistantdeveloper@gmail.com", font=("Calibri", 13)).pack()

def exit_app():
    email_screen.destroy()

# ------------------ Main Account Screen ------------------
def main_account_screen():
    global main_screen
    main_screen = Tk()
    main_screen.title("Account Login")
    main_screen.geometry('450x600')
    main_screen['bg'] = 'gray38'
    main_screen.state('zoomed')

    Label(text="Email virtual assistant", bg="gold1", width="400", height="5",
          font=("bold", 20, "bold")).pack()
    Label(text="Select Your Choice", width="30", height=3, font=("arial black", 13)).pack()
    Label(text="").pack()
    Button(text="Login", height="1", width="20", font=("arial black", 13), command=login).pack()
    Label(text="").pack()
    Button(text="Register", height="1", width="20", font=("arial black", 13), command=register).pack()
    talk('Hello user! Welcome to email virtual assistant.')

    main_screen.mainloop()

# ------------------ Entry Point ------------------
if __name__ == "__main__":
    from .db import init_db
    init_db()
    main_account_screen()