import requests

TOKEN = "8162038277:AAGbfXZlKiKXD0CZgpyz44jqBwfF1kJQEWM"
CHAT_ID = 6031995167
msg = "👋 Welcome to RVSCET BOT! Glad to see you here 😄Sit back and enjoy — I’ve got something awesome for you ✨"

url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
data = {"chat_id": CHAT_ID, "text": msg}

r = requests.post(url, json=data)  # json instead of data
print(r.text)