"""
Отправляет в Telegram сообщение «для тебя 💮» с кнопкой «открыть»,
которая запускает Mini App (веб-страницу index.html, выложенную на HTTPS).
Использует только стандартную библиотеку Python — ничего доустанавливать не нужно.

Использование:
    1) В @BotFather создать бота (/newbot) и взять токен.
    2) Написать боту любое слово и запустить  python bot.py --whoami
       (скрипт напечатает ваш chat_id).
    3) Задать переменные окружения:
         PowerShell:  $env:TG_TOKEN="123456:AA..."; $env:TG_CHAT_ID="123456789"
         cmd:         set TG_TOKEN=123456:AA...
         и в любой оболочке: APP_URL=https://твой-проект.vercel.app/
    4) python bot.py
"""

import json
import os
import sys
import urllib.error
import urllib.request

TOKEN = os.environ.get("TG_TOKEN", "9042319307:AAFaFhhQnMMgOkAZl-L8iGmmMim4-dx_pTw")
APP_URL = os.environ.get("APP_URL", "https://example.com/")


def api(method: str, payload: dict | None = None, timeout: int = 15) -> dict:
    """Вызов метода Bot API. Возвращает разобранный JSON-ответ Telegram."""
    url = f"https://api.telegram.org/bot{TOKEN}/{method}"
    data, headers = None, {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8"))
        except Exception:
            return {"ok": False, "error_code": e.code, "description": str(e)}
    except urllib.error.URLError as e:
        return {"ok": False, "description": f"нет связи с Telegram: {e.reason}"}


def whoami() -> None:
    """Печатает chat_id последних чатов, писавших боту."""
    r = api("getUpdates")
    if not r.get("ok"):
        sys.exit(f"Telegram ответил ошибкой: {r.get('description', r)}")
    seen = set()
    for upd in r.get("result", []):
        msg = upd.get("message") or upd.get("edited_message") or {}
        chat = msg.get("chat") or {}
        cid = chat.get("id")
        if cid and cid not in seen:
            seen.add(cid)
            name = chat.get("first_name") or chat.get("title") or ""
            print(cid, name)
    if not seen:
        print("Сообщений пока нет: напишите своему боту любое слово и повторите.")


def send_gift(chat_id: str, url: str) -> None:
    payload = {
        "chat_id": chat_id,
        "text": "для тебя 💮",
        "reply_markup": {
            "inline_keyboard": [[{
                "text": "открыть",
                "web_app": {"url": url},
            }]]
        },
    }
    r = api("sendMessage", payload)
    if r.get("ok"):
        print("Отправлено ✅  (message_id =", r["result"].get("message_id"), ")")
    else:
        sys.exit(f"Telegram не принял сообщение: {r.get('description', r)}")


if __name__ == "__main__":
    if not TOKEN:
        sys.exit("Не задан TG_TOKEN")
    if "--whoami" in sys.argv:
        whoami()
    else:
        if not os.environ.get("TG_CHAT_ID"):
            sys.exit("Не задан TG_CHAT_ID (узнать: python bot.py --whoami)")
        if not APP_URL.startswith("https://") or "example.com" in APP_URL:
            sys.exit("Задайте APP_URL — https-адрес вашего index.html (Telegram не откроет http)")
        send_gift(os.environ["TG_CHAT_ID"], APP_URL)
