import speech_recognition as sr
import webbrowser
import musiclibrary
import requests
import time
import subprocess
import re
import xml.etree.ElementTree as ET
from openai import OpenAI

recognizer = sr.Recognizer()


def speak(text):
    print("jarvis:", text)
        # PowerShall ke lire text ke safe banao 
    safe_text = re.sub(r"[^a-zA-Z0-9 ,.!?]", " ",str(text))
    safe_text = safe_text.replace("'","").replace('"', "")
    try:
        ps_cmd= f'$v = New-object -ComObject SAPI.SpVoice; $v.Speak("{safe_text}")'
        subprocess.run(["powershell", "-Command", ps_cmd], check= False)
    except Exception as e:
        print("Voice Error:", e)

def ai_process(command):
    try:
        client = OpenAI(
            base_url="http://127.0.0.1:11434/v1",
            api_key = "ollama"
        )
        completion = client.chat.completions.create(
            model = "qwen2.5:0.5b",
            messages=[
                {"role": "system","content": "you are a virtual assistant named javis skilled in general task like alexa and google cloud"},
                {"role": "user","content": command}
            ]
        )
        return completion.choices[0].message.content
    except Exception as e:
        print("AI Error:", e)
        return "Sorry, main abhi jawab nahi de pa raha hoon."
        
    
def get_news():
    """Fetch and speak up to five recent Google News headlines."""
    try:
        # Google News RSS (india - English)
        url = "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"
        r = requests.get(url, timeout=10)
        r.raise_for_status()

        root = ET.fromstring(r.content)
        headlines = []
        for item in root.findall(".//item")[:5]:
            title = item.find("title")
            if title is not None and title.text:
                headlines.append(title.text.strip())

        if not headlines:
            speak("No news found.")
            return

        speak("Here are the top headlines:")

        for i, headline in enumerate(headlines,start=1):
                clean_headline = headline.replace("&", "and")
                clean_headline= re.sub(r"[^a-zA-Z0-9 ,.!?]"," ", clean_headline)
                speak(f"News {i}: {clean_headline}")
           
    except Exception as e:
        print("Error fetching news:", e)
        speak("Sorry, I couldn't fetch the news at the moment.")

def processcommand(c):
    c_lower = c.lower()

    if "open youtube" in c.lower():
        speak("opening youtube")
        webbrowser.open("https://www.youtube.com")
    elif "open google" in c.lower():
        speak("opening google")
        webbrowser.open("https://www.google.com")
    elif "open facebook" in c.lower():
        speak("opening facebook")
        webbrowser.open("https://www.facebook.com")
    elif "open instagram" in c.lower():
        speak("opening instagram")
        webbrowser.open("https://www.instagram.com")
    elif "open twitter" in c.lower():
        speak("opening twitter")
        webbrowser.open("https://www.twitter.com")
    elif "open gmail" in c.lower():
        speak("opening gmail")
        webbrowser.open("https://mail.google.com/mail/u/0/#inbox")
    elif "news" in c.lower() or "khabar" in c.lower():
        get_news()
    elif c_lower.startswith("play"):
        parts = c_lower.split(" ")
        if len(parts) > 1 and parts[1] in musiclibrary.music:
            speak("playing" + parts[1])
            webbrowser.open(musiclibrary.music[parts[1]])
        else:
            speak("kuch nahi hai ")
    else:
        reply = ai_process(c)
        speak(reply)


if __name__ == "__main__":
    speak("initializing jarvis...")
    time.sleep(1)

    while True:
        r = sr.Recognizer() 


        print("recognizing...")
        try:
            with sr.Microphone() as source:
                print("listening...")
                r.adjust_for_ambient_noise(source,duration=0.5)
                audio = r.listen(source,timeout=5,phrase_time_limit=3)
            word = r.recognize_google(audio)
            print("suna: ", word)
            if "jarvis" in word.lower():
                speak("Yes sir")
                time.sleep(0.8)
                #listen for command
                with sr.Microphone() as source:
                    print("jarvis active...")
                    r.adjust_for_ambient_noise(source,duration=0.3)
                    audio = r.listen(source,timeout=6,phrase_time_limit=5)
               
                command = r.recognize_google(audio)
                print("Command:", command)

                processcommand(command)
        
        except sr.WaitTimeoutError:
            print("Timeout: kuch bola nahi gaya")
        except sr.UnknownValueError:
             print("Aawaz samajh nahi aaye.")
        except Exception as e:
            print("Error: ", repr(e))