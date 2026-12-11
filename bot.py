import os
import random
import threading
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
STRIPE_PAYMENT_LINK = "https://buy.stripe.com/YOUR_PAYMENT_LINK"

LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]

VOCABULARY = {
    "A1": [("Haus","house / uy"),("Wasser","water / suv"),("Essen","food / ovqat"),("Arbeit","work / ish"),("Freund","friend / do'st"),("Schule","school / maktab"),("Familie","family / oila"),("Auto","car / mashina"),("Buch","book / kitob"),("Stadt","city / shahar")],
    "A2": [("Termin","appointment / uchrashuv"),("Rechnung","bill / hisob"),("Umwelt","environment / atrof-muhit"),("Gesundheit","health / salomatlik"),("Reise","trip / sayohat"),("Erfahrung","experience / tajriba"),("Verkehr","traffic / transport"),("Wohnung","apartment / kvartira"),("Einkauf","shopping / xarid"),("Terminplan","schedule / jadval")],
    "B1": [("Verantwortung","responsibility / mas'uliyat"),("Entscheidung","decision / qaror"),("Herausforderung","challenge / qiyinchilik"),("Verbesserung","improvement / yaxshilanish"),("Zusammenarbeit","cooperation / hamkorlik"),("Meinung","opinion / fikr"),("Vorteil","advantage / afzallik"),("Nachteil","disadvantage / kamchilik"),("Lösung","solution / yechim"),("Ziel","goal / maqsad")],
    "B2": [("Nachhaltigkeit","sustainability / barqarorlik"),("Zusammenhang","connection / bog'liqlik"),("Auswirkung","impact / ta'sir"),("Voraussetzung","prerequisite / shart"),("Lösungsansatz","approach to a solution"),("Entwicklung","development / rivojlanish"),("Verantwortlichkeit","accountability"),("Ressource","resource / resurs"),("Perspektive","perspective / nuqtai nazar"),("Analyse","analysis / tahlil")],
    "C1": [("Ambivalenz","ambivalence"),("Differenzierung","differentiation"),("Reflexion","reflection"),("Konsequenz","consequence"),("Relevanz","relevance"),("Komplexität","complexity"),("Diskrepanz","discrepancy"),("Implikation","implication"),("Präzisierung","clarification"),("Argumentation","argumentation")],
    "C2": [("Dissonanz","dissonance"),("Präzision","precision"),("Nuance","nuance"),("Subtilität","subtlety"),("Eloquenz","eloquence"),("Kongruenz","congruence"),("Divergenz","divergence"),("Kohärenz","coherence"),("Ambiguität","ambiguity"),("Reflexivität","reflexivity")],
}

GRAMMAR = {
    "A1": [("Ich ___ ein Student.", ["bin","ist","sind","bist"],0),("Du ___ Deutsch.", ["sprichst","sprecht","sprechen","spricht"],0),("Das ist ___ Buch.", ["ein","eine","einen","einem"],0),("Wir ___ aus Usbekistan.", ["kommen","kommt","komme","kommst"],0)],
    "A2": [("Ich habe gestern ___.", ["gearbeitet","arbeitet","arbeiten","arbeitete"],0),("Wir ___ nach Berlin gefahren.", ["sind","haben","ist","war"],0),("Er sagt, dass er müde ___.", ["ist","sei","war","wird"],0),("Ich möchte Deutsch ___.", ["lernen","lernt","lerne","gelernt"],0)],
    "B1": [("Wenn ich mehr Zeit ___, würde ich reisen.", ["hätte","habe","hatte","haben"],0),("Das Buch, ___ ich gestern gekauft habe, ist interessant.", ["das","den","dem","der"],0),("Ich freue mich darauf, dich ___ sehen.", ["zu","um zu","dass","weil"],0),("Obwohl er krank war, ging er ___ Arbeit.", ["zur","zu der","zu","zum"],0)],
    "B2": [("Die Politik hat einen großen Einfluss ___ die Wirtschaft.", ["auf","an","über","in"],0),("Es ist wichtig, dass man Verantwortung ___.", ["übernimmt","übernehmen","übernahm","übernommen"],0),("___ der hohen Nachfrage wurden die Preise erhöht.", ["Aufgrund","Wegen","Trotz","Trotzdem"],0),("Er äußerte Zweifel ___ der Wirksamkeit der Maßnahme.", ["an","über","an der","über die"],0)],
    "C1": [("Die Studie legt nahe, dass der Zusammenhang ___ ist.", ["kausal","kausalen","kausale","kausaler"],0),("Die Maßnahme wurde ___ der aktuellen Lage eingeführt.", ["angesichts","trotz","wegen","aufgrund"],0),("Er sprach mit bemerkenswerter ___.", ["Präzision","Präzision","Präzision","Präzision"],0),("Die Debatte zeigte eine bemerkenswerte ___.", ["Ambivalenz","Ambivalenz","Ambivalenz","Ambivalenz"],0)],
    "C2": [("Seine Argumentation war äußerst ___.", ["differenziert","differenziert","differenziert","differenziert"],0),("Die Debatte zeigte eine bemerkenswerte ___.", ["Ambivalenz","Ambivalenz","Ambivalenz","Ambivalenz"],0),("Er sprach mit bemerkenswerter ___.", ["Präzision","Präzision","Präzision","Präzision"],0),("Der Text zeichnet sich durch hohe ___ aus.", ["Kohärenz","Kohärenz","Kohärenz","Kohärenz"],0)],
}

DAILY_LESSON = {
    "A1": "Introduce yourself, talk about family, food, work and daily routine.",
    "A2": "Talk about travel, health, shopping, appointments and everyday problems.",
    "B1": "Express opinions, describe experiences, talk about plans and simple arguments.",
    "B2": "Discuss society, work, education, environment and abstract topics.",
    "C1": "Understand complex texts, write structured arguments and speak fluently.",
    "C2": "Understand nuanced texts, express ideas precisely and discuss complex topics.",
}

users = {}


def get_user(user_id):
    if user_id not in users:
        users[user_id] = {"level": "A1", "xp": 0, "streak": 0, "last_active": None, "premium": False}
    return users[user_id]


def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📚 Daily Lesson", callback_data="lesson")],
        [InlineKeyboardButton("🔤 Vocabulary", callback_data="vocab")],
        [InlineKeyboardButton("🧠 Grammar Quiz", callback_data="grammar")],
        [InlineKeyboardButton("📊 My Progress", callback_data="progress")],
        [InlineKeyboardButton("⭐ Premium", callback_data="premium")],
        [InlineKeyboardButton("🌍 Change Level", callback_data="change_level")],
    ])


def level_menu():
    return InlineKeyboardMarkup([[InlineKeyboardButton(l, callback_data=f"level:{l}")] for l in LEVELS])


def quiz_keyboard(options, correct):
    rows = []
    for i, opt in enumerate(options):
        rows.append([InlineKeyboardButton(f"{chr(65+i)}) {opt}", callback_data=f"ans:{i}:{correct}")])
    return InlineKeyboardMarkup(rows)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_user(update.effective_user.id)
    user["streak"] = 1
    user["last_active"] = date.today().isoformat()
    await update.message.reply_text(
        "🇩🇪 Welcome to DeutschMaster Bot!\n\nLearn German from A1 to C2 with daily lessons.\n\nChoose your level:",
        reply_markup=level_menu(),
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🇩🇪 DeutschMaster Bot\n\nCommands:\n/start — Start the bot\n/help — Show help\n\nUse the buttons to choose your level and practice German."
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = get_user(update.effective_user.id)
    data = query.data

    if data.startswith("level:"):
        level = data.split(":")[1]
        user["level"] = level
        await query.edit_message_text(
            f"✅ Level selected: {level}\n\n🎯 Focus: {DAILY_LESSON[level]}\n\nWhat would you like to do?",
            reply_markup=main_menu(),
        )

    elif data == "change_level":
        await query.edit_message_text("🌍 Choose your German level:", reply_markup=level_menu())

    elif data == "lesson":
        level = user["level"]
        word, meaning = random.choice(VOCABULARY[level])
        user["xp"] += 10
        await query.edit_message_text(
            f"📚 Daily Lesson — {level}\n\n🎯 Today’s focus:\n{DAILY_LESSON[level]}\n\n🔤 New word:\n{word} — {meaning}\n\nGreat job! +10 XP",
            reply_markup=main_menu(),
        )

    elif data == "vocab":
        level = user["level"]
        word, meaning = random.choice(VOCABULARY[level])
        user["xp"] += 5
        await query.edit_message_text(
            f"🔤 Vocabulary — {level}\n\n{word} = {meaning}\n\nTry to make one sentence with this word. +5 XP",
            reply_markup=main_menu(),
        )

    elif data == "grammar":
        level = user["level"]
        question, options, correct = random.choice(GRAMMAR[level])
        await query.edit_message_text(
            f"🧠 Grammar Quiz — {level}\n\n{question}\n\nChoose the correct answer:",
            reply_markup=quiz_keyboard(options, correct),
        )

    elif data.startswith("ans:"):
        _, chosen, correct = data.split(":")
        chosen, correct = int(chosen), int(correct)
        if chosen == correct:
            user["xp"] += 10
            text = f"✅ Correct! +10 XP\n\nTotal XP: {user['xp']}"
        else:
            text = f"❌ Not quite. Correct answer: {chr(65+correct)}\n\nTotal XP: {user['xp']}"
        await query.edit_message_text(text, reply_markup=main_menu())

    elif data == "progress":
        await query.edit_message_text(
            f"📊 Your Progress\n\nLevel: {user['level']}\nXP: {user['xp']}\nStreak: {user['streak']} day(s)\nPremium: {'Yes' if user['premium'] else 'No'}",
            reply_markup=main_menu(),
        )

    elif data == "premium":
        keyboard = [
            [InlineKeyboardButton("💳 Upgrade to Premium", url=STRIPE_PAYMENT_LINK)],
            [InlineKeyboardButton("⬅️ Back", callback_data="back")],
        ]
        await query.edit_message_text(
            "⭐ DeutschMaster Premium\n\nUnlock:\n• Unlimited daily lessons\n• Full A1–C2 course\n• More vocabulary and grammar\n• AI writing correction\n• Speaking practice\n• Exam simulation\n• Personal study plan\n\nPrice: $4.99 / month",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    elif data == "back":
        await query.edit_message_text("🇩🇪 DeutschMaster Bot\n\nWhat would you like to do?", reply_markup=main_menu())


class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, *args):
        pass


def run_server():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Health).serve_forever()


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is not set")
    threading.Thread(target=run_server, daemon=True).start()
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_handler))
    print("Bot started...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
