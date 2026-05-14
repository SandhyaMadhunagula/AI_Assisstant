import speech_recognition as sr
from gtts import gTTS
import os
import sys
import wikipedia
import webbrowser
import subprocess
import time
import playsound
import requests
import datetime
import pywhatkit as kit
import pyautogui
import screen_brightness_control as sbc
import difflib  # Imported but currently unused
import music_library  # Must be in the same folder
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys


# --- API Keys (SECURITY WARNING: Use Environment Variables in production) ---
weather_api = weather_api
openrouter_api= openrouter_api 
recognizer = sr.Recognizer()
###########
"""
def open_whatsapp():
    username = os.getenv("USERNAME")
    whatsapp_path = rf" C:\Program Files\WindowsApps\5319275A.WhatsAppDesktop_2.2535.3.0_x64__cv1g1gvanyjgm"
    if os.path.exists(whatsapp_path):
        speak("Opening WhatsApp desktop app.")
        os.startfile(whatsapp_path)
        time.sleep(10)  # Wait for app to open
        return "desktop"
    else:
        speak("WhatsApp desktop app not found. Opening WhatsApp Web.")
        webbrowser.open("https://web.whatsapp.com")
        return "web"
        """


def open_whatsapp():
    try:
        # Launch Microsoft WhatsApp Desktop (UWP version)
        subprocess.run(
            ['explorer.exe', 'shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App'],
            check=True
        )
        speak("Opening WhatsApp Desktop app...")
        return "desktop"
    except Exception as e:
        print("Failed to open WhatsApp Desktop:", e)
        speak("WhatsApp Desktop not found. Opening WhatsApp Web instead.")
        webbrowser.open("https://web.whatsapp.com")
        return "web"


def send_message_desktop(contact, message):
    # Activate search box (Ctrl + F)
    pyautogui.hotkey('ctrl', 'f')
    time.sleep(1)
    pyautogui.typewrite(contact)
    time.sleep(2)
    pyautogui.press('enter')
    time.sleep(2)
    pyautogui.typewrite(message)
    time.sleep(1)
    pyautogui.press('enter')

def whatsapp_interaction():
    print("Starting WhatsApp interaction")  # Debug print
    mode = open_whatsapp()
    print(f"WhatsApp opened in mode: {mode}")  # Debug print
    speak("Which contact should I open?")
    contact = listen().strip()
    print(f"Contact received: '{contact}'")  # Debug print
    if contact == "":
        speak("No contact specified. Aborting.")
        return
    speak(f"Do you want to send a message to {contact}?")
    response = listen().strip().lower()
    if "yes" in response or "send" in response:
        speak("What message do you want to send?")
        message = listen().strip()
        print(f"Message received: '{message}'")  # Debug print
        if message == "":
            speak("No message specified. Aborting.")
            return
        if mode == "desktop":
            send_message_desktop(contact, message)
            speak(f"Message sent to {contact}.")
        else:
            speak("Sorry, sending messages via WhatsApp Web is not implemented yet.")
    else:
        speak(f"Okay, opening chat with {contact}.")


        #########################3
def speak(text):
    """Converts text to speech and plays it."""
    print("AI Assistant said:", text)
    ts = gTTS(text=text, lang="en", slow=False, tld="com")  #com for 'US' accent ,"co.in" for indian users
    file_name = "voice.mp3"
    ts.save(file_name)
    playsound.playsound(file_name)
    os.remove(file_name)

def listen():
    """Listens for a voice command, or accepts typed input."""
    choice = input("Press Enter to speak or type your command: ").strip()
    if choice:
        return choice.lower()

    with sr.Microphone() as source:
        print("Listening 🧏🏻‍♀️...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        recognizer.energy_threshold = 300
        recognizer.dynamic_energy_threshold = False

        try:
            audio = recognizer.listen(source)
            cmnd = recognizer.recognize_google(audio, language="en-in")
            print("SANDHYA said:", cmnd)
            return cmnd.lower()
        except sr.UnknownValueError:
            print("Sorry, could not understand the audio.")
            return ""
        except sr.RequestError:
            print("Could not request results; check your internet connection.")
            return ""
        except sr.WaitTimeoutError:
            return ""  # Ignore timeout

def chat_with_openrouter(prompt):
    """Send a prompt to OpenRouter AI and get response."""
    headers = {"Authorization": f"Bearer {openrouter_api}"}
    json_data = {
        "model": "openai/gpt-3.5-turbo",
        "messages": [
            {"role": "system", "content": "You are Friday, Sandhya's personal AI assistant."},
            {"role": "user", "content": prompt}
        ]
    }
    try:
        r = requests.post("https://openrouter.ai/api/v1/chat/completions",
                          headers=headers, json=json_data, timeout=8)
        r.raise_for_status()
        res = r.json()
        return res.get("choices", [{}])[0].get("message", {}).get("content", "⚠️ No response from AI")
    except requests.exceptions.RequestException as e:
        print(f"Error communicating with OpenRouter: {e}")
        return "Sorry, I'm having trouble connecting to the chat service."

def get_weather(city):
    """Fetches weather data for a given city."""
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_api}&units=metric"
    try:
        res = requests.get(url, timeout=5).json()
        if res.get("main"):
            temp = res["main"]["temp"]
            return f"The temperature in {city.title()} is {temp}°C."
        else:
            return "I couldn't find weather data for that city."
    except requests.exceptions.RequestException:
        return "I'm having trouble getting weather information. Please check your internet connection."

def mycommand(p):
    """Executes commands based on the recognized text."""
    p_lower = p.lower()

    # Web & Social Media
    if "instagram" in p_lower or "insta-reels" in p_lower:
        webbrowser.open("https://instagram.com")
    elif "youtube" in p_lower:
        webbrowser.open("https://youtube.com")
    elif "github" in p_lower or "repositories" in p_lower:
        webbrowser.open("https://github.com")
    elif "linkedin" in p_lower:
        webbrowser.open("https://linkedin.com")
    elif p_lower.startswith("open "):
        topic = p_lower.replace("open", "").strip()
        speak(f"Opening {topic}...")
        webbrowser.open(f"https://{topic.replace(' ', '')}.com")  # minimal fix: safe URL
    elif "open whatsapp" in p_lower:
        whatsapp_interaction()

    # System & Device
    elif "open settings" in p_lower:
       # os.system("start ms-settings:")
       #os.system('powershell -Command "Start-Process ms-settings:"')
       os.system('start ms-settings:') #using cmd it works
      # os.system('powershell -Command "Start-Process ms-settings:"') #using powershell it wprks


    elif "open file manager" in p_lower:
        os.system("explorer")
    elif "volume up" in p_lower:
        pyautogui.press("volumeup")
    elif "volume down" in p_lower:
        pyautogui.press("volumedown")
    elif "mute" in p_lower:
        pyautogui.press("volumemute")
    elif "brightness up" in p_lower:
        sbc.set_brightness(min(sbc.get_brightness()[0] + 20, 100))
    elif "brightness down" in p_lower:
        sbc.set_brightness(max(sbc.get_brightness()[0] - 20, 0))
    elif "brightness full" in p_lower:
        sbc.set_brightness(100)
    elif "brightness zero" in p_lower:
        sbc.set_brightness(0)

    # Time & Date
    elif "time" in p_lower:
        time = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {time}.")
    elif "date today" in p_lower:
        today = datetime.datetime.now().strftime("%A, %d %B %Y")
        speak(f"Today is {today}.")

    # Music
    elif p_lower.startswith("play "):
        song = p_lower.replace("play", "", 1).strip()
        if hasattr(music_library, 'music') and song in music_library.music:
            webbrowser.open(music_library.music[song])
            speak(f"Playing {song} from your local playlist.")
        elif song:
            speak(f"Playing {song} on YouTube.")
            kit.playonyt(song)
        else:
            speak("Tell me which song do you want to listen to.")
    elif "my playlist" in p_lower:
        speak("Opening your playlist.")
        webbrowser.open("https://open.spotify.com/playlist/7LAjNHRgIIpuPXWrtbDJ21?si=X8t6bF_vQzq9AVHiVjJcMw")

    # Information & Search
    elif "information" in p_lower or "tell me about" in p_lower or "who is" in p_lower or "what is" in p_lower:
        speak("What topic would you like to know about?")
        topic = listen()
        if topic:
            try:
                info = wikipedia.summary(topic, sentences=3, auto_suggest=True, redirect=True)
                speak(info)
            except (wikipedia.exceptions.PageError, wikipedia.exceptions.DisambiguationError):
                speak("Sorry, I couldn't find a clear page on that topic. Searching on Google.")
                webbrowser.open(f"https://www.google.com/search?q={topic.replace(' ', '+')}")
    elif "google" in p_lower or "search" in p_lower:
        speak("What do you want to search?")
        topic = listen()
        if topic:
            webbrowser.open(f"https://www.google.com/search?q={topic}")
            speak(f"Here is what I found for {topic}.")
    elif "weather" in p_lower:
        city = p_lower.replace("what is the weather in", "").replace("weather in", "").replace("weather", "").strip()
        if not city:
            city = "Hyderabad"
        report = get_weather(city)
        speak(report)
    elif "send message" in p_lower:
        speak("To whom should I send the message? (Manual number entry required in console)")
        speak("Feature initiated. Check console for prompts.")

    # General
    elif "you are the best" in p_lower:
        speak("Thank you! That means a lot to me.")
    elif "good bye" in p_lower or "exit" in p_lower or "quit" in p_lower:
        speak("Good bye, boss. Your AI Assistant is going offline.")
        sys.exit(0)
    else:
        reply = chat_with_openrouter(p)
        speak(reply)
# --- Main Program ---
if __name__ == "__main__":
    speak("Activating AI Assistant...")
    """
    while True:
        try:
            with sr.Microphone() as source:
                print("Listening for wake word 'ai'...")
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=3)
            word = recognizer.recognize_google(audio)
            if word.lower() == "ai":
                speak("Yes Boss")
                while True:
                    cmnd = listen()
                    if cmnd:
                        mycommand(cmnd)
                    if "exit" in cmnd or "quit" in cmnd or "good bye" in cmnd:
                        break
        except sr.WaitTimeoutError:
            pass
        except sr.UnknownValueError:
            pass
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
    """
    while True:
        try:
            choice = input("Press Enter and say 'AI' to activate, or type 'ai' to activate: ").strip().lower()
            if choice == "ai":
                speak("Yes Boss")
                while True:
                    cmnd = listen()
                    if cmnd:
                        mycommand(cmnd)
                        if "exit" in cmnd or "quit" in cmnd:
                            speak("Good bye boss, your AI Assistant is going offline.")
                            sys.exit(0)
            else:
                with sr.Microphone() as source:
                    print("Listening for wake word 'ai'...")
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
                word = recognizer.recognize_google(audio)
                if word.lower() == "ai":
                    speak("Yes Boss")
                    while True:
                        cmnd = listen()
                        if cmnd:
                            mycommand(cmnd)
                            if "exit" in cmnd or "quit" in cmnd:
                                speak("Good bye boss, your AI Assistant is going offline.")
                                sys.exit(0)
        except Exception as e:
            print("Error:", e)
