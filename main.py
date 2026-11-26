"""dc-chat — Discord auto-chat.

Sends random messages from messages.txt to a Discord channel at random
intervals. The token is read from the DISCORD_TOKEN environment variable
(preferred) or from token.txt (local fallback, gitignored — never commit it).
"""

import os
import random
import time
from datetime import datetime

import pyfiglet
import requests
from colorama import Fore, init

init(autoreset=True)

API_BASE = "https://discord.com/api/v10"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    banner = pyfiglet.figlet_format("dc-chat", font="slant")
    print(Fore.CYAN + banner)
    print(Fore.WHITE + "=" * 50)
    print(Fore.CYAN + "Discord Auto Chat Bot")
    print(Fore.CYAN + "GitHub: https://github.com/wxyz47/dc-chat")
    print(Fore.WHITE + "=" * 50 + "\n")


def log_message(message, status="INFO"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    color = {
        "INFO": Fore.WHITE,
        "SUCCESS": Fore.GREEN,
        "ERROR": Fore.RED,
        "WARNING": Fore.YELLOW,
    }.get(status, Fore.WHITE)
    print(f"{Fore.BLUE}[{timestamp}] {color}[{status}] {message}")


def load_token():
    token = os.environ.get("DISCORD_TOKEN", "").strip()
    if token:
        return token
    try:
        with open("token.txt", encoding="utf-8") as f:
            return f.readline().strip()
    except FileNotFoundError:
        return ""


def load_messages(path="messages.txt"):
    with open(path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def ask_int(prompt, env_name, minimum=1):
    raw = os.environ.get(env_name, "").strip()
    while True:
        if not raw:
            raw = input(Fore.CYAN + prompt).strip()
        try:
            value = int(raw)
            if value < minimum:
                raise ValueError
            return value
        except ValueError:
            log_message(f"Please enter a number >= {minimum}.", "WARNING")
            raw = ""


def ask_channel_id():
    raw = os.environ.get("CHANNEL_ID", "").strip()
    while True:
        if not raw:
            raw = input(Fore.CYAN + "Enter Channel ID: ").strip()
        if raw.isdigit():
            return raw
        log_message("Channel ID must be numeric (right-click channel > Copy Channel ID).", "WARNING")
        raw = ""


def main():
    clear_screen()
    print_banner()

    token = load_token()
    if not token or token == "YOUR_DISCORD_TOKEN_HERE":
        log_message("No token found. Set DISCORD_TOKEN or put your token in token.txt (see README).", "ERROR")
        return

    try:
        messages = load_messages()
    except FileNotFoundError:
        log_message("messages.txt not found. Copy messages.example.txt to messages.txt and edit it.", "ERROR")
        return
    if not messages:
        log_message("messages.txt is empty — add at least one message, one per line.", "ERROR")
        return

    channel_id = ask_channel_id()
    delay_min = ask_int("Set Minimum Message Send Delay (seconds): ", "DELAY_MIN")
    delay_max = ask_int("Set Maximum Message Send Delay (seconds): ", "DELAY_MAX")
    if delay_max < delay_min:
        log_message("Maximum delay was below minimum — swapping them.", "WARNING")
        delay_min, delay_max = delay_max, delay_min

    print(Fore.YELLOW + "\nStarting in:")
    for i in range(3, 0, -1):
        print(Fore.YELLOW + str(i))
        time.sleep(1)

    clear_screen()
    print_banner()
    headers = {"Authorization": token}
    url = f"{API_BASE}/channels/{channel_id}/messages"

    while True:
        try:
            content = random.choice(messages)
            r = requests.post(url, json={"content": content}, headers=headers, timeout=30)

            if r.status_code in (200, 201):
                log_message(f"Message sent: {content}", "SUCCESS")
            elif r.status_code == 429:
                retry_after = 5.0
                try:
                    retry_after = float(r.json().get("retry_after", 5))
                except Exception:
                    pass
                log_message(f"Rate limited by Discord — waiting {retry_after:.1f}s", "WARNING")
                time.sleep(retry_after)
                continue
            elif r.status_code in (401, 403):
                log_message(f"Failed: {r.status_code} — token invalid or no permission for this channel. Stopping.", "ERROR")
                return
            elif r.status_code == 404:
                log_message("Failed: 404 — channel not found. Check the Channel ID. Stopping.", "ERROR")
                return
            else:
                log_message(f"Failed to send message: {r.status_code} {r.text[:200]}", "ERROR")

            delay = random.uniform(delay_min, delay_max)
            log_message(f"Waiting {delay:.1f} seconds before next message", "INFO")
            time.sleep(delay)

        except requests.RequestException as e:
            log_message(f"Network error: {e}", "ERROR")
            time.sleep(5)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log_message("\nProgram stopped by user", "WARNING")
