import os
import smtplib
from email.message import EmailMessage
from .voice import talk, rec
from .contacts import get_contacts
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Get credentials from environment
SENDER_EMAIL = os.getenv("EMAIL_USER")
SENDER_PASSWORD = os.getenv("EMAIL_PASS")

if not SENDER_EMAIL or not SENDER_PASSWORD:
    raise ValueError("Please set EMAIL_USER and EMAIL_PASS in .env file")

def send_email(receiver, subject, message):
    """Send email using Gmail SMTP."""
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        
        email = EmailMessage()
        email['From'] = SENDER_EMAIL
        email['To'] = receiver
        email['Subject'] = subject
        email.set_content(message)
        server.send_message(email)
        server.quit()
        return True
    except Exception as e:
        print(f"[EMAIL ERROR] {e}")
        talk("Failed to send email. Please check your internet connection.")
        return False

def get_email_info(current_user):
    """Guide user through voice-based email sending with dynamic contacts."""
    talk('Hello! To whom do you want to send an email?')
    
    name = rec()
    if not name:
        return

    # Load contacts from DB
    contact_dict = get_contacts(current_user)
    
    if name in contact_dict:
        receiver = contact_dict[name]
        talk(f"Found contact: {name}.")
    else:
        talk("Invalid email. Please type it manually in the console.")
        receiver = input("Enter email: ").strip()

    talk('What is the subject of your email?')
    subject = rec()

    talk('Tell me the message for your email.')
    message = rec()    

    send_email(receiver, subject, message)
    talk('Your email has been sent successfully.')

   
