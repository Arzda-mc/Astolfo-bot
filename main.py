import os
import re
import logging
from flask import Flask, request, jsonify
import requests

# ==============================
# ASTOLFO BOT
# Creator: @Arzda_1
# ==============================

TOKEN = os.getenv("RUBIKA_TOKEN", "").strip()

ALLOWED_LINK = (
    "https://rubika.ir/joing/"
    "BCAGGBCEB0KONMGZHJCTJFIKTABBXZTI"
)

WELCOME = """
🕸 𝑽𝑬𝑳𝑽𝑬𝑻 𝑮𝑰𝑹𝑳𝑺 🎀

୨ৎ به جمع گرم و دوست‌داشتنی ما خوش اومدی! ♡

امیدواریم لحظات قشنگی کنار اعضای گروه داشته باشی.

𓆩 📜 قوانـین گـپ 𓆪

୨ৎ بی‌احترامی ممنوع
୨ৎ دعوا و حاشیه ممنوع
୨ৎ تبلیغ ممنوع
୨ৎ اسپم ممنوع
୨ৎ احترام به همه واجبه

♡ خوش بگذرونید و مهربون باشید ♡

🔗 لینک گروه:
""" + ALLOWED_LINK

logging.basicConfig(level=logging.INFO)
app = Flask(__name__)

BASE_URL = "https://botapi.rubika.ir/v3/"


def api(method, data=None):
    if not TOKEN:
        logging.error("RUBIKA_TOKEN is missing")
        return {}

    try:
        response = requests.post(
            BASE_URL + TOKEN + "/" + method,
            json=data or {},
            timeout=15
        )
        result = response.json()

        if result.get("status") != "OK":
            logging.warning("API error: %s", result)

        return result

    except Exception:
        logging.exception("API request failed")
        return {}


def send_message(chat_id, text):
    return api("sendMessage", {
        "chat_id": chat_id,
        "text": text
    })


def delete_message(chat_id, message_id):
    return api("deleteMessage", {
        "chat_id": chat_id,
        "message_id": message_id
    })


def contains_forbidden_link(text):
    if not text:
        return False

    # تشخیص لینک‌های دارای دامنه یا آدرس اینترنتی
    pattern = (
        r'(?i)(https?://|www\.|'
        r'\b[a-z0-9-]+\.(?:ir|com|net|org|'
        r'info|io|me|co|app|xyz|top)\b)'
    )

    links = re.findall(pattern, text)

    if not links:
        return False

    # فقط پیام دقیقاً دارای لینک مجاز پذیرفته می‌شود
    normalized = text.strip()

    if normalized == ALLOWED_LINK:
        return False

    return True


def handle_message(update):
    message = update.get("message", {})

    chat_id = message.get("chat_id")
    message_id = message.get("message_id")
    text = message.get("text", "")

    if not chat_id:
        return

    if contains_forbidden_link(text):
        if message_id:
            delete_message(chat_id, message_id)
            logging.info("Forbidden link detected")
        return


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "bot": "Astolfo",
        "creator": "@Arzda_1",
        "status": "online"
    })


@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        update = request.get_json(silent=True) or {}

        logging.info("Update received")

        handle_message(update)

        return jsonify({"ok": True})

    except Exception:
        logging.exception("Webhook error")
        return jsonify({"ok": False}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
