# Voice-Based Email System 🎤📧

A Python-based desktop application that allows users to compose and send emails using voice commands.  
Built with **Tkinter**, **SpeechRecognition**, **pyttsx3**, and **SQLite**.

## 🚀 Features
- 🎙️ **Voice-driven email composition**
- 🔐 **Secure user registration & login** (passwords hashed with `bcrypt`)
- ⭐ **Manage favorite contacts** (add, view, delete)
- 🗣️ **Text-to-speech assistant** for all actions
- 📩 **Send emails via Gmail SMTP**
- 🗃️ **Local SQLite database** (no external servers)

## ⚙️ Setup Instructions

### 1. Clone the Repository
```bash
git clone https://github.com/prathameshchougale/voice-based-email-system.git
cd voice-based-email-system 
```


2. Install Dependencies
```bash
pip install -r requirements.txt
```

3. Configure Environment Variables
Copy .env.example to .env and add your Gmail + App Password:
```bash 
EMAIL_USER=your_email@gmail.com
EMAIL_PASS=your_16_char_app_password
```


⚠️ Note: For Gmail, you must enable App Passwords (not your normal password).
Go to Google Account → Security → App Passwords.


4. Run the Application
```bash
python -m src.main
```