import requests
from bs4 import BeautifulSoup
import time
import json
import sys
import threading

# === SETTINGS ===
NOTICE_URL = "https://www.rvscollege.ac.in/notification/"
TELEGRAM_TOKEN = "8162038277:AAGbfXZlKiKXD0CZgpyz44jqBwfF1kJQEWM"
CHAT_ID = "6031995167"
CHECK_INTERVAL = 300  # seconds (5 minutes)
LAST_NOTICE_FILE = "last_notices.json"

# === FUNCTIONS ===
def get_notices():
    r = requests.get(NOTICE_URL, timeout=10)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    notices = []
    for li in soup.select("div.inner-content ul li"):
        text = li.get_text(strip=True)
        link = li.find("a")
        href = link["href"] if link else ""
        notices.append((text, href))
    return notices


def load_last():
    try:
        with open(LAST_NOTICE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_last(lst):
    with open(LAST_NOTICE_FILE, "w", encoding="utf-8") as f:
        json.dump(lst, f, ensure_ascii=False, indent=2)


def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": msg}
    try:
        requests.post(url, data=data, timeout=10).raise_for_status()
    except Exception as e:
        print("Telegram send failed:", e, file=sys.stderr)


def check_notices():
    last = load_last()
    while True:
        try:
            now = get_notices()
            new = [n for n in now if n not in last]
            if new:
                for text, link in new:
                    msg = f"📢 New Notice:\n{text}\n🔗 {link}"
                    send_telegram(msg)
                save_last(now)
                last = now
        except Exception as e:
            print("Error:", e, file=sys.stderr)
        time.sleep(CHECK_INTERVAL)


# === HANDLE /start COMMAND ===
def listen_for_start():
    offset = None
    welcome_msg = (
        "👋 Welcome to RVS Notice Bot!\n"
        "Stay updated with the latest college news, events & announcements 🏫\n"
        "You'll never miss an update again 💡\n"
        "Sit back and relax — I've got you covered! 😄✨\n"
        "koi v student tenson mat lo, sabka dhyan rakhunga! 😉"
    )

    while True:
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates"
            params = {"timeout": 10, "offset": offset}
            r = requests.get(url, params=params, timeout=15)
            data = r.json()

            if "result" in data:
                for update in data["result"]:
                    offset = update["update_id"] + 1
                    message = update.get("message", {})
                    text = message.get("text", "")

                    if text == "/start":
                        chat_id = message["chat"]["id"]
                        send_telegram(welcome_msg)
        except Exception as e:
            print("Listener error:", e)
        time.sleep(2)


# === MAIN ===
if __name__ == "__main__":
    # run notice checker & /start listener together
    threading.Thread(target=check_notices, daemon=True).start()
    listen_for_start()