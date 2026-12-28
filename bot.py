"""
Lily Telegram bot: inline message + Mini App buttons.

Required environment variables:
  TG_TOKEN       - token from @BotFather (keep it private)
  WEB_APP_URL    - HTTPS URL of your Mini App website
  INLINE_APP_URL - optional direct Mini App link, e.g.
                   https://t.me/lily_bot_py/<short_name>?startapp

Run: py bot.py
Only one copy of this script should poll updates at a time.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

TOKEN = os.environ.get("TG_TOKEN", "9042319307:AAFaFhhQnMMgOkAZl-L8iGmmMim4-dx_pTw").strip()
WEB_APP_URL = os.environ.get("WEB_APP_URL", "https://sakuki21.github.io/").strip()
INLINE_APP_URL = os.environ.get("INLINE_APP_URL", "https://t.me/lily_bot_py_bot/for_you").strip()
API_BASE = f"https://api.telegram.org/bot{TOKEN}/"
BOT_USERNAME = "@lily_bot_py_bot"


def api(method, payload=None, timeout=40):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(API_BASE + method, data=data, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        try:
            return json.loads(error.read().decode("utf-8"))
        except Exception:
            return {"ok": False, "description": f"HTTP {error.code}: {error.reason}"}
    except urllib.error.URLError as error:
        return {"ok": False, "description": f"Network error: {error.reason}"}


def send_private_gift(chat_id):
    result = api("sendMessage", {
        "chat_id": chat_id,
        "text": "для тебя 💮",
        "reply_markup": {
            "inline_keyboard": [[{
                "text": "открыть",
                "web_app": {"url": WEB_APP_URL}
            }]]
        }
    })
    if not result.get("ok"):
        print("sendMessage error:", result.get("description"))


def answer_inline_query(query):
    # Inline-result buttons use a URL. A web_app button is not available
    # for arbitrary inline-result chats.
    item = {
        "type": "article",
        "id": "lily_gift",
        "title": "для тебя 💮",
        "description": "Отправить сообщение в этот чат",
        "input_message_content": {"message_text": "для тебя 💮"}
    }

    if INLINE_APP_URL:
        item["reply_markup"] = {
            "inline_keyboard": [[{
                "text": "открыть",
                "url": INLINE_APP_URL
            }]]
        }

    result = api("answerInlineQuery", {
        "inline_query_id": query["id"],
        "results": [item],
        "cache_time": 0,
        "is_personal": True
    })
    if not result.get("ok"):
        print("answerInlineQuery error:", result.get("description"))


def handle_message(message):
    text = message.get("text", "").strip()
    chat_id = message.get("chat", {}).get("id")
    if not chat_id:
        return

    if text.startswith("/start"):
        api("sendMessage", {
            "chat_id": chat_id,
            "text": (
                f"Привет! 💮\n\nВызови меня в любом чате через "
                f"@{BOT_USERNAME} и выбери результат.\n\n"
                "В личном чате со мной команда /gift отправит "
                "сообщение с кнопкой Mini App."
            )
        })
    elif text.startswith("/gift"):
        send_private_gift(chat_id)


def main():
    global BOT_USERNAME
    if not TOKEN:
        sys.exit("Не задан TG_TOKEN. Укажи токен в переменных окружения.")
    if not WEB_APP_URL.startswith("https://"):
        sys.exit("WEB_APP_URL должен начинаться с https://")

    me = api("getMe")
    if not me.get("ok"):
        sys.exit("Ошибка авторизации: " + str(me.get("description")))
    BOT_USERNAME = me["result"]["username"]

    # Use long polling; remove any webhook previously configured.
    webhook = api("deleteWebhook", {"drop_pending_updates": False})
    if not webhook.get("ok"):
        sys.exit("Не удалось отключить webhook: " + str(webhook.get("description")))

    print(f"Бот @{BOT_USERNAME} запущен.")
    print(f"Inline: @{BOT_USERNAME} привет")
    print("Оставь окно открытым. Для остановки нажми Ctrl+C.")

    offset = None
    while True:
        payload = {"timeout": 30, "allowed_updates": ["message", "inline_query"]}
        if offset is not None:
            payload["offset"] = offset

        updates = api("getUpdates", payload, timeout=40)
        if not updates.get("ok"):
            description = updates.get("description", "unknown error")
            print("getUpdates error:", description)
            if "Conflict" in description or "terminated by other getUpdates" in description:
                print("Уже запущен другой экземпляр бота. Останови его.")
                time.sleep(5)
            else:
                time.sleep(3)
            continue

        for update in updates.get("result", []):
            offset = update["update_id"] + 1
            if "inline_query" in update:
                answer_inline_query(update["inline_query"])
            elif "message" in update:
                handle_message(update["message"])


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nБот остановлен.")
