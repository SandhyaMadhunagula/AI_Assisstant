from gtts import gTTS
import playsound
import os

tts = gTTS(text="Good morning!", lang="en", slow=False)
filename = "good_morning.mp3"
tts.save(filename)
playsound.playsound(filename)
os.remove(filename)

"""

import speech_recognition as sr

recognizer = sr.Recognizer()

with sr.Microphone() as source:
    print("Say something:")
    audio = recognizer.listen(source)
    print("Got audio")
"""