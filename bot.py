
import json
import os
import sys
import time
import urllib.request
import urllib.error

TOKEN = os.environ.get("TG_TOKEN", "9042319307:AAFaFhhQnMMgOkAZl-L8iGmmMim4-dx_pTw")
APP_URL = os.environ.get(
    "APP_URL",
    "https://sakuki21.github.io/"
)

# URL кнопки в Inline Mode
APP_BUTTON_URL = os.environ.get("APP_BUTTON_URL", APP_URL)


def api(method, payload=None, timeout=40):
    url = f"https://api.telegram.org/bot{TOKEN}/{method}"

    data = None
    headers = {}

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(
        url, data=data, headers=headers
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))

    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8"))
        except Exception:
            return {"ok": False, "description": str(e)}

    except Exception as e:
        return {"ok": False, "description": str(e)}


def send_gift(chat_id):
    """Отправляет сообщение с настоящей кнопкой Mini App."""

    payload = {
        "chat_id": chat_id,
        "text": "для тебя 💮",
        "reply_markup": {
            "inline_keyboard": [[
                {
                    "text": "открыть",
                    "web_app": {"url": APP_URL}
                }
            ]]
        }
    }

    result = api("sendMessage", payload)

    if result.get("ok"):
        print("Подарок отправлен!")
    else:
        print("Ошибка:", result.get("description"))


def answer_inline(query):
    """Обработка Inline Mode."""

    results = [{
        "type": "article",
        "id": "gift_001",
        "title": "для тебя 💮",
        "description": "Отправить сообщение с кнопкой открытия",
        "input_message_content": {
            "message_text": "для тебя 💮"
        },
        "reply_markup": {
            "inline_keyboard": [[
                {
                    "text": "открыть",
                    "url": APP_BUTTON_URL
                }
            ]]
        }
    }]

    result = api("answerInlineQuery", {
        "inline_query_id": query["id"],
        "results": results,
        "cache_time": 0,
        "is_personal": True
    })

    if not result.get("ok"):
        print("Inline error:", result.get("description"))


def handle_message(message):
    text = message.get("text", "")
    chat_id = message["chat"]["id"]

    if text.startswith("/start"):
        api("sendMessage", {
            "chat_id": chat_id,
            "text": (
                "Привет! 💮\n\n"
                "Команды:\n"
                "/gift — отправить подарок\n\n"
                "Также можно использовать меня "
                "в любом чате через @lily_bot_py"
            )
        })

    elif text.startswith("/gift"):
        send_gift(chat_id)


def main():
    if not TOKEN:
        sys.exit("Укажи TG_TOKEN в переменных окружения.")

    if not APP_URL.startswith("https://"):
        sys.exit("APP_URL должен начинаться с https://")

    me = api("getMe")

    if not me.get("ok"):
        sys.exit("Ошибка авторизации: " + str(me))

    username = me["result"]["username"]

    print(f"Бот @{username} запущен!")
    print(f"Inline Mode: @{username}")
    print("Ожидание сообщений...")

    offset = 0

    while True:
        try:
            updates = api("getUpdates", {
                "offset": offset,
                "timeout": 30,
                "allowed_updates": [
                    "message",
                    "inline_query"
                ]
            })

            if not updates.get("ok"):
                print("Ошибка Telegram:", updates)
                time.sleep(3)
                continue

            for update in updates.get("result", []):
                offset = update["update_id"] + 1

                if "inline_query" in update:
                    answer_inline(update["inline_query"])

                elif "message" in update:
                    handle_message(update["message"])

        except KeyboardInterrupt:
            print("Бот остановлен.")
            break

        except Exception as e:
            print("Ошибка:", e)
            time.sleep(3)


if __name__ == "__main__":
    main()
