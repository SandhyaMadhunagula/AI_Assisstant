import speech_recognition as sr
from gtts import gTTS
import os
import sys
import wikipedia
import webbrowser
import playsound
import requests
import datetime
import pywhatkit as kit
import pyautogui
import screen_brightness_control as sbc

# --- API Keys ---
weather_api = os.getenv("weather_api")

recognizer = sr.Recognizer()

def speak(text):
    print("AI Assistant said:", text)
    ts = gTTS(text=text, lang="en", slow=False)
    file_name = "her_voice.mp3"
    ts.save(file_name)
    playsound.playsound(file_name)
    os.remove(file_name)

def listen():
    with sr.Microphone() as source:  # fixed: missing parentheses
        print("Listening 🧏🏻‍♀️...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        recognizer.energy_threshold = 300
        recognizer.dynamic_energy_threshold = False

        try:
            audio = recognizer.listen(source)
            cmnd = recognizer.recognize_google(audio, language="en-in")
            print("Sandhya Said:", cmnd)
            return cmnd.lower()
        except sr.UnknownValueError:
            print("Sorry could not understand the audio")
            return ""
        except sr.RequestError:
            print("Could not request results; check your internet connection.")
            return ""

def get_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_api}&units=metric"
    res = requests.get(url).json()
    if res.get("main"):
        temp = res["main"]["temp"]
        return f"{city.title()} temperature is {temp}°C"
    return "Unable to find weather data"

def chat_with_openrouter(prompt):
    api_key = os.getenv("OPENROUTER_API_KEY")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    json_data = {
        "model": "openai/gpt-3.5-turbo",
        "messages": [
            {"role": "system", "content": "You are Sandhya's personal AI assistant."},
            {"role": "user", "content": prompt}
        ]
    }
    try:
        r = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=json_data,
            timeout=8
        )
        r.raise_for_status()
        res = r.json()
        return res.get("choices", [{}])[0].get("message", {}).get("content", "⚠️ No response")
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        return "Sorry, I am having trouble connecting to the chat service."
def mycommand(p):
    p_lower = p.lower()

    # System commands
    if "open settings" in p_lower:
        os.system("start ms-settings:")
    elif "open file manager" in p_lower:
        os.system("explorer")
        
    elif "volume up" in p_lower:
        pyautogui.press("volumeup")
    elif "volume down" in p_lower:
        pyautogui.press("volumedown")
    elif "mute" in p_lower:
        pyautogui.press("volumemute")
    elif "brightness up" in p_lower:
        sbc.set_brightness(min(sbc.get_brightness()[0]+20, 100))
    elif "brightness down" in p_lower:
        sbc.set_brightness(max(sbc.get_brightness()[0]-20, 0))
    elif "brightness full" in p_lower:
        sbc.set_brightness(100)
    elif "brightness zero" in p_lower:
        sbc.set_brightness(0)

    # Time & Date
    elif "time" in p_lower:
        time = datetime.datetime.now().strftime("%H:%M %p")
        speak(f"The current time is {time}")
    elif "date today" in p_lower:
        today = datetime.datetime.now().strftime("%A, %d %B %Y")
        speak(f"Today is {today}")

    # Web search & info
    elif "google" in p_lower or "search" in p_lower:
        speak("What do you want to search?")
        topic = listen()
        webbrowser.open(f"https://www.google.com/search?q={topic}")
        speak(f"Here is what I found for {topic}")
    elif "information" in p_lower:
        speak("What information do you want?")
        topic = listen()
        try:
            info = wikipedia.summary(topic, sentences=3)
            speak(info)
        except:
            speak("Sorry, I couldn't find anything on that.")

    # Weather
    elif "weather" in p_lower:
        city = p_lower.replace("weather in", "").replace("what is the weather in", "").strip()
        if not city: city = "Hyderabad"
        speak(get_weather(city))

    # Play music
    elif p_lower.startswith("play"):
        song = p_lower.replace("play", "", 1).strip()
        if song:
            speak(f"Playing {song} on YouTube")
            kit.playonyt(song)
        else:
            speak("Tell me which song you want to listen")

    # General conversation
    elif "you're the best" in p_lower:
        speak("Thank you! That means a lot 😊")
    else:
        reply = chat_with_openrouter(p)
        speak(reply)

# --- Main program ---
if __name__ == "__main__":
    speak("Activating AI Assistant...")

    while True:
        try:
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
