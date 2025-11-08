# ascii_viewer.py
import os
import sys
import time
import requests
from html.parser import HTMLParser
from colorama import Fore, Style, init
init(autoreset=True)


class ASCIIParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.collect = False
        self.lines = []

    def handle_starttag(self, tag, attrs):
        if tag in ["p", "span"]:
            self.collect = True

    def handle_endtag(self, tag):
        if tag in ["p", "span"]:
            self.collect = False

    def handle_data(self, data):
        if self.collect and data.strip():
            self.lines.append(data)


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def save_to_history(content):
    os.makedirs("history", exist_ok=True)
    timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
    path = f"history/{timestamp}.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(Fore.GREEN + f"✅ Saved to {path}")


def fetch_ascii_art(url):
    try:
        clear_screen()
        print(Fore.CYAN + "Fetching ASCII art...")
        for step in ["Connecting", "Downloading", "Parsing"]:
            print(Fore.YELLOW + f" → {step}...", end="\r")
            time.sleep(0.7)
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        parser = ASCIIParser()
        parser.feed(response.text)
        ascii_text = "\n".join(parser.lines)
        clear_screen()
        print(Fore.GREEN + "✅ ASCII Art fetched successfully!\n")
        print(Style.BRIGHT + ascii_text)
        save_to_history(ascii_text)
        print("\n" + Fore.MAGENTA + "Press Enter to return to menu...")
        input()
    except requests.exceptions.RequestException as e:
        print(Fore.RED + f"⚠️ Network error: {e}")
        input(Fore.MAGENTA + "\nPress Enter to return...")
    except Exception as e:
        print(Fore.RED + f"❌ Error: {e}")
        input(Fore.MAGENTA + "\nPress Enter to return...")


def main():
    TEST_URL = "https://docs.google.com/document/d/e/2PACX-1vSmVmKxyqWZ-piMuUS251weVuIABoqm7tSyFP-GqpM9atKcV2ShZMmt5mA2-uDg_9kVFS7Q1jeB84m0/pub"
    CHALLENGE_URL = "https://docs.google.com/document/d/e/2PACX-1vS6_z9WRAQj3MfAjR2_G0V72OQREUCN8CKGmHWsVBv4LG3N-VVOh4uIjgGNJ8ZwHxslmGp7F8_bhTuF/pub"
    while True:
        clear_screen()
        print(Fore.CYAN + Style.BRIGHT + "ASCII Art Viewer\n")
        print(Fore.YELLOW + "Choose an option:")
        print("1. Run Test (F ASCII)")
        print("2. Run Challenge (Task)")
        print("3. Paste Custom URL")
        print("4. Clear Screen")
        print("5. Exit\n")
        choice = input(Fore.GREEN + "Enter your choice: ").strip()
        if choice == "1":
            fetch_ascii_art(TEST_URL)
        elif choice == "2":
            fetch_ascii_art(CHALLENGE_URL)
        elif choice == "3":
            url = input(
                Fore.CYAN + "\nPaste your Google Doc public URL: ").strip()
            if url:
                fetch_ascii_art(url)
            else:
                print(Fore.RED + "⚠️ Invalid input.")
                time.sleep(1)
        elif choice == "4":
            clear_screen()
        elif choice == "5":
            clear_screen()
            print(Fore.GREEN + "Exiting... Have a great day, Yihun!")
            time.sleep(1)
            sys.exit()
        else:
            print(Fore.RED + "Invalid choice!")
            time.sleep(1)


if __name__ == "__main__":
    main()
