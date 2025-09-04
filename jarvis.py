import speech_recognition as sr
import webbrowser
import pyttsx3
import os
import subprocess
import threading
import tkinter as tk

recognizer = sr.Recognizer()
engine = pyttsx3.init()

def speak(text):
    engine.say(text)
    engine.runAndWait()

def open_website(url):
    try:
        webbrowser.open(url)
        speak(f"Opening {url.split('//')[-1].split('/')[0]}")
    except Exception as e:
        speak("Sorry, I couldn't open the website.")
        print(f"Webbrowser error: {e}")

def lock_screen():
    os.system("rundll32.exe user32.dll,LockWorkStation")
    speak("Locking the screen.")

def shutdown():
    speak("Shutting down the computer.")
    os.system("shutdown /s /t 1")

def restart():
    speak("Restarting the computer.")
    os.system("shutdown /r /t 1")

def sleep():
    speak("Putting the computer to sleep.")
    os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

def open_chrome():
    subprocess.Popen("start chrome", shell=True)
    speak("Opening Chrome browser.")

def open_file_explorer():
    subprocess.Popen("explorer")
    speak("Opening File Explorer.")

def open_notepad():
    subprocess.Popen("notepad")
    speak("Opening Notepad.")

def open_calculator():
    subprocess.Popen("calc")
    speak("Opening Calculator.")

def open_folder(folder_name):
    folder_path = os.path.expanduser(f"~\\{folder_name}")
    if os.path.exists(folder_path):
        subprocess.Popen(f'explorer "{folder_path}"')
        speak(f"Opening {folder_name} folder.")
    else:
        speak(f"Folder {folder_name} not found.")

def open_file(file_name):
    file_path = os.path.expanduser(f"~\\{file_name}")
    if os.path.exists(file_path):
        os.startfile(file_path)
        speak(f"Opening {file_name}.")
    else:
        speak(f"File {file_name} not found.")

def search_google(query):
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    webbrowser.open(url)
    speak(f"Searching Google for {query}.")

def volume_up():
    for _ in range(5):
        subprocess.call("nircmd.exe changesysvolume 2000", shell=True)
    speak("Volume increased.")

def volume_down():
    for _ in range(5):
        subprocess.call("nircmd.exe changesysvolume -2000", shell=True)
    speak("Volume decreased.")

def mute_volume():
    subprocess.call("nircmd.exe mutesysvolume 1", shell=True)
    speak("Volume muted.")

command_map = {
    "open google": "https://google.com",
    "open facebook": "https://facebook.com",
    "open youtube": "https://youtube.com",
    "open linkedin": "https://linkedin.com",
    "open twitter": "https://twitter.com",
    "open github": "https://github.com",
}

def process_command(c):
    c_lower = c.lower()
    # Browser actions
    for phrase, url in command_map.items():
        if phrase in c_lower:
            speak(f"Opening {phrase.split('open ')[-1]}.")
            open_website(url)
            return
    # Windows actions
    if "lock screen" in c_lower:
        speak("Locking the screen.")
        lock_screen()
        return
    if "shutdown" in c_lower:
        speak("Shutting down the computer.")
        shutdown()
        return
    if "restart" in c_lower:
        speak("Restarting the computer.")
        restart()
        return
    if "sleep" in c_lower:
        speak("Putting the computer to sleep.")
        sleep()
        return
    if "open chrome" in c_lower:
        speak("Opening Chrome browser.")
        open_chrome()
        return
    if "open file explorer" in c_lower or "open explorer" in c_lower:
        speak("Opening File Explorer.")
        open_file_explorer()
        return
    if "open notepad" in c_lower:
        speak("Opening Notepad.")
        open_notepad()
        return
    if "open calculator" in c_lower:
        speak("Opening Calculator.")
        open_calculator()
        return
    if "volume up" in c_lower:
        speak("Increasing volume.")
        volume_up()
        return
    if "volume down" in c_lower:
        speak("Decreasing volume.")
        volume_down()
        return
    if "mute volume" in c_lower or "mute" in c_lower:
        speak("Muting volume.")
        mute_volume()
        return
    if "open folder" in c_lower:
        folder_name = c_lower.replace("open folder", "").strip()
        if folder_name:
            speak(f"Opening folder {folder_name}.")
            open_folder(folder_name)
        else:
            speak("Please specify the folder name.")
        return
    if "open file" in c_lower:
        file_name = c_lower.replace("open file", "").strip()
        if file_name:
            speak(f"Opening file {file_name}.")
            open_file(file_name)
        else:
            speak("Please specify the file name.")
        return
    if "search google for" in c_lower:
        query = c_lower.replace("search google for", "").strip()
        if query:
            speak(f"Searching Google for {query}.")
            search_google(query)
        else:
            speak("Please specify what to search for.")
        return
    speak("Sorry, I don't know that command.")
    print("Command not recognized.")

def show_popup_and_listen():
    """Show a popup window and listen for a command."""
    root = tk.Tk()
    root.title("Jarvis Activated")
    root.geometry("350x120+800+400")
    label = tk.Label(root, text="Listening for your command...", font=("Arial", 14))
    label.pack(expand=True)
    root.update()

    # Listen for command while popup is open
    command = None
    try:
        with sr.Microphone() as command_source:
            recognizer.adjust_for_ambient_noise(command_source, duration=0.3)
            command_audio = recognizer.listen(command_source, timeout=5, phrase_time_limit=5)
            try:
                command = recognizer.recognize_google(command_audio)
                print(f"Command recognized: {command}")
                process_command(command)
            except sr.UnknownValueError:
                print("Could not understand command. Please try again.")
                speak("Sorry, I didn't catch that command.")
            except sr.RequestError as e:
                print(f"Could not request results for command: {e}")
                speak("I am having trouble connecting to the internet.")
    except Exception as e:
        print(f"Error listening for command: {e}")

    root.destroy()

def listen_and_process():
    while True:
        try:
            with sr.Microphone() as source:
                print("Listening for wake word...")
                recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = recognizer.listen(source, timeout=4, phrase_time_limit=4)

            try:
                heard = recognizer.recognize_google(audio).lower()
                print(f"Heard: {heard}")

                # Wake word detection
                if "jarvis" in heard or "hey jarvis" in heard:
                    show_popup_and_listen()  # Run synchronously, not in a thread
                else:
                    print("Wake word not detected. Going back to standby.")

            except sr.UnknownValueError:
                print("Could not understand audio. Retrying...")
                continue
            except sr.RequestError as e:
                print(f"Could not request results from Google Speech Recognition service; check your internet connection: {e}")
                speak("I am having trouble connecting to the internet.")
                continue

        except sr.WaitTimeoutError:
            print("No speech detected. Going back to standby.")
            continue
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            continue

if __name__ == "__main__":
    speak("Initializing Jarvis...")
    print("Jarvis is ready. Say 'Jarvis' to activate.")

    listen_and_process()