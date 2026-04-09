import json
import time
import urllib.parse
import urllib.request
from simpleeval import simple_eval
import math
import os

TOKEN = os.getenv("TOKEN")

BASE_URL = f"https://api.telegram.org/bot{TOKEN}/"


# -------------------------------------------------
# API helper
# -------------------------------------------------
def api_get(method, params=None):
    url = BASE_URL + method

    if params:
        url += "?" + urllib.parse.urlencode(params)

    with urllib.request.urlopen(url) as response:
        data = response.read().decode("utf-8")

    return json.loads(data)


# -------------------------------------------------
# Send message (con formattazione Markdown)
# -------------------------------------------------
def send_message(chat_id, text):
    api_get("sendMessage", {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown"
    })


# -------------------------------------------------
# Get updates
# -------------------------------------------------
def get_updates(offset=None):
    params = {}

    if offset:
        params["offset"] = offset

    return api_get("getUpdates", params)


# -------------------------------------------------
# Process update
# -------------------------------------------------
def process_update(update):

    message = update.get("message")
    if not message:
        return

    chat_id = message["chat"]["id"]
    testo = message.get("text")

    if not testo:
        return

    comando = testo.split()[0]

    # -----------------------
    # /start
    # -----------------------
    if comando.startswith("/start"):
        send_message(chat_id,
            "*Ciao!* 👋\n\n"
            "Sono un *bot calcolatrice*.\n\n"
            "Scrivi un'espressione matematica:\n"
            "`2+2`\n\n"
            "Usa:\n"
            "/help → guida\n"
            "/info → informazioni"
        )
        return

    # -----------------------
    # /help
    # -----------------------
    if comando.startswith("/help"):
        send_message(chat_id,
            "*📚 GUIDA COMANDI*\n\n"
            
            "➕ Addizione:\n"
            "`2+2`\n\n"
            
            "➖ Sottrazione:\n"
            "`5-3`\n\n"
            
            "✖️ Moltiplicazione:\n"
            "`4*3`\n\n"
            
            "➗ Divisione:\n"
            "`10/2`\n\n"
            
            "🔼 Potenza:\n"
            "`2^3` oppure `2**3`\n\n"
            
            "√ Radice quadrata:\n"
            "`sqrt(16)` oppure `√16`\n\n"
            
            "📐 Espressioni:\n"
            "`(2+3)*4`\n"
        )
        return

    # -----------------------
    # /info
    # -----------------------
    if comando.startswith("/info"):
        send_message(chat_id,
            "*ℹ️ INFO BOT*\n\n"
            "Questo bot esegue *calcoli matematici*.\n\n"
            
            "*Supporta:*\n"
            "`+  -  *  /`\n"
            "`potenze`\n"
            "`radici`\n\n"
            
            "*Creato da:* Jacopo Recupero 🚀"
        )
        return

    # -----------------------
    # CALCOLI
    # -----------------------
    testo = testo.replace("^", "**")
    testo = testo.replace("√", "sqrt")

    try:
        risultato = simple_eval(testo, functions={"sqrt": math.sqrt})
    except ZeroDivisionError:
        send_message(chat_id, "Divisione per zero")
        return
    except:
        send_message(chat_id, "Operazione non valida")
        return

    send_message(chat_id, str(risultato))


# -------------------------------------------------
# RUN BOT
# -------------------------------------------------
def run_bot():
    print("Bot started...")

    last_update_id = None

    while True:
        data = get_updates(last_update_id)

        for update in data["result"]:
            process_update(update)
            last_update_id = update["update_id"] + 1

        time.sleep(1)


run_bot()