import speech_recognition as sr
import pyttsx3

def talk(text):
    """Convert text to speech."""
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()

def rec():
    """Listen to microphone and return recognized text (lowercase)."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        audio = r.listen(source)
    try:
        txt = r.recognize_google(audio)
        return txt.lower()
    except:
        talk("Sorry, I couldn't hear you.")
        return ""



