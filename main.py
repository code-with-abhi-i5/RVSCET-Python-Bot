import requests
from bs4 import BeautifulSoup
from telegram import Bot
import os
import time
from datetime import datetime

# ✅ Your Bot Token & Chat ID
BOT_TOKEN = "8162038277:AAGbfXZlKiKXD0CZgpyz44jqBwfF1kJQEWM"
CHAT_ID = "6031995167"
URL = "https://rvscollege.ac.in/notification/"

bot = Bot(token=BOT_TOKEN)

def check_notice():
    try:
        response = requests.get(URL)
        soup = BeautifulSoup(response.text, "html.parser")

        table = soup.find("table")
        rows = table.find_all("tr")

        first_notice = rows[1]  # first row is latest notice
        cols = first_notice.find_all("td")

        date = cols[1].text.strip()
        title = cols[2].text.strip()
        pdf_link = cols[3].find("a")["href"]

        if not pdf_link.startswith("http"):
            pdf_link = "https://rvscollege.ac.in" + pdf_link

        # Check last notice
        if not os.path.exists("last_notice.txt"):
            open("last_notice.txt", "w").close()

        with open("last_notice.txt", "r") as f:
            last_title = f.read()

        if title != last_title:
            pdf_data = requests.get(pdf_link).content
            clean_title = title.replace("/", "-").replace(" ", "_")
            file_name = f"{date}_{clean_title}.pdf"

            with open(file_name, "wb") as f:
                f.write(pdf_data)

            send_time = datetime.now().strftime("%d-%m-%Y | %I:%M %p")
            caption = (
                f"📢 *New College Notice*\n\n"
                f"📝 {title}\n"
                f"📅 Notice Date: {date}\n"
                f"⏰ Sent Time: {send_time}"
            )

            bot.send_document(
                chat_id=CHAT_ID,
                document=open(file_name, "rb"),
                caption=caption,
                parse_mode="Markdown"
            )

            with open("last_notice.txt", "w") as f:
                f.write(title)

            print("✅ Notice sent to Telegram")
        else:
            print("❌ No new notice")

    except Exception as e:
        print("⚠️ Error:", e)

# 🔁 Run every 5 minutes
while True:
    check_notice()
    time.sleep(300)  # 300 seconds = 5 min