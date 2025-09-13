import tkinter as tk
from tkinter import scrolledtext
import threading
import speech_recognition as sr
from gtts import gTTS
import playsound
import os
import google.generativeai as genai
from PIL import Image, ImageTk

# --- CONFIGURATION ---
# Paste your Google API Key here
GOOGLE_API_KEY = AIzaSyBI9qgvNa0HU1wfaHtx1fWppdFMa_g1ldY 

# Configure the Gemini API
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-1.5-pro-latest')
# We create a chat session to maintain context in the conversation
chat = model.start_chat(history=[])

# --- CORE FUNCTIONS ---

def speak(text):
    """Converts text to speech and plays it."""
    try:
        # Update GUI to show the assistant is talking
        app.update_assistant_status("Speaking...")
        app.set_assistant_animation('talking')

        tts = gTTS(text=text, lang='en', tld='co.in') # Using Indian English accent
        filename = "response.mp3"
        tts.save(filename)
        playsound.playsound(filename)
        os.remove(filename)

    except Exception as e:
        print(f"Error in speech synthesis: {e}")
    finally:
        # Revert GUI status after speaking
        app.update_assistant_status("Listening...")
        app.set_assistant_animation('idle')


def listen():
    """Listens for user input via microphone and returns the text."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        app.update_assistant_status("Listening for your command...")
        print("Listening...")
        r.pause_threshold = 1
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source)

    try:
        app.update_assistant_status("Recognizing...")
        print("Recognizing...")
        query = r.recognize_google(audio, language='en-in')
        print(f"User said: {query}\n")
        app.display_message(f"You: {query}\n")
        return query.lower()
    except sr.UnknownValueError:
        print("Could not understand audio")
        speak("I'm sorry, I didn't catch that. Could you please repeat?")
        return None
    except sr.RequestError as e:
        print(f"Could not request results; {e}")
        speak("I'm having trouble connecting to the speech service.")
        return None

def get_gemini_response(question):
    """Sends a question to Gemini and gets a response."""
    try:
        app.update_assistant_status("Thinking...")
        # Send the user's query to the chat session
        response = chat.send_message(question)
        return response.text
    except Exception as e:
        print(f"Error communicating with Gemini: {e}")
        return "I'm facing an issue with my connection to the AI model right now."


# --- MAIN APPLICATION LOGIC ---

def process_command(query):
    """Processes the user's command and performs the required action."""
    if 'exit' in query or 'quit' in query or 'goodbye' in query:
        speak("Goodbye! Happy coding!")
        app.root.quit()
        return

    # For any other query, send it to the Gemini AI
    ai_response = get_gemini_response(query)
    app.display_message(f"Assistant: {ai_response}\n")
    speak(ai_response)


# --- ANIMATED GUI CLASS ---

class AssistantApp:
    def __init__(self, root):
        self.root = root
        self.root.title("B.Tech CSE Study Assistant")
        self.root.geometry("800x600")
        self.root.configure(bg='#282c34') # Dark background

        # Load animation frames
        self.idle_image = ImageTk.PhotoImage(Image.open("assistant_idle.png").resize((200, 200)))
        self.talking_image = ImageTk.PhotoImage(Image.open("assistant_talking.png").resize((200, 200)))

        # Animation label
        self.animation_label = tk.Label(root, image=self.idle_image, bg='#282c34')
        self.animation_label.pack(pady=10)

        # Status label
        self.status_label = tk.Label(root, text="Click 'Start Listening' to begin", fg="white", bg='#282c34', font=("Helvetica", 14))
        self.status_label.pack(pady=5)

        # Scrolled text for conversation history
        self.conversation_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=90, height=20, bg="#2c313a", fg="white", font=("Helvetica", 11))
        self.conversation_area.pack(pady=10, padx=10)

        # Listen button
        self.listen_button = tk.Button(root, text="Start Listening", command=self.start_listening_thread, font=("Helvetica", 12), bg="#61afef", fg="white")
        self.listen_button.pack(pady=20)

    def start_listening_thread(self):
        """Starts the main listening loop in a separate thread to keep the GUI responsive."""
        self.listen_button.config(state=tk.DISABLED)
        # A thread is used so the GUI doesn't freeze while the assistant is listening or speaking
        thread = threading.Thread(target=self.main_loop)
        thread.daemon = True # Allows the main program to exit even if threads are running
        thread.start()

    def main_loop(self):
        """The main loop that listens for a command and processes it."""
        speak("Hello! I am your AI study assistant. How can I help you with your B.Tech studies today?")
        while True:
            query = listen()
            if query:
                process_command(query)
                if 'exit' in query or 'quit' in query or 'goodbye' in query:
                    break
        self.listen_button.config(state=tk.NORMAL)


    def update_assistant_status(self, message):
        """Updates the status label on the GUI."""
        self.status_label.config(text=message)
        self.root.update_idletasks()

    def display_message(self, message):
        """Displays a message in the conversation text area."""
        self.conversation_area.insert(tk.END, message)
        self.conversation_area.see(tk.END) # Auto-scroll to the bottom
        self.root.update_idletasks()

    def set_assistant_animation(self, state):
        """Changes the assistant's animation image."""
        if state == 'talking':
            self.animation_label.config(image=self.talking_image)
        else: # 'idle' or any other state
            self.animation_label.config(image=self.idle_image)
        self.root.update_idletasks()


if __name__ == "__main__":
    root = tk.Tk()
    app = AssistantApp(root)
    root.mainloop()
