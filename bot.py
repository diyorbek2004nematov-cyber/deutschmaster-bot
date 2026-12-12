import os
import asyncio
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
    "A1": [("Haus","uy"),("Wasser","suv"),("Essen","ovqat"),("Arbeit","ish"),("Freund","do'st"),("Schule","maktab"),("Familie","oila"),("Auto","mashina"),("Buch","kitob"),("Stadt","shahar")],
    "A2": [("Termin","uchrashuv"),("Rechnung","hisob"),("Umwelt","atrof-muhit"),("Gesundheit","salomatlik"),("Reise","sayohat"),("Erfahrung","tajriba"),("Verkehr","transport"),("Wohnung","kvartira"),("Einkauf","xarid"),("Terminplan","jadval")],
    "B1": [("Verantwortung","mas'uliyat"),("Entscheidung","qaror"),("Herausforderung","qiyinchilik"),("Verbesserung","yaxshilanish"),("Zusammenarbeit","hamkorlik"),("Meinung","fikr"),("Vorteil","afzallik"),("Nachteil","kamchilik"),("Lösung","yechim"),("Ziel","maqsad")],
    "B2": [("Nachhaltigkeit","barqarorlik"),("Zusammenhang","bog'liqlik"),("Auswirkung","ta'sir"),("Voraussetzung","shart"),("Lösungsansatz","yechim yo'li"),("Entwicklung","rivojlanish"),("Verantwortlichkeit","javobgarlik"),("Ressource","resurs"),("Perspektive","nuqtai nazar"),("Analyse","tahlil")],
    "C1": [("Ambivalenz","ikkiyuzlamalik"),("Differenzierung","farqlash"),("Reflexion","mulohaza"),("Konsequenz","oqibat"),("Relevanz","dolzarblik"),("Komplexität","murakkablik"),("Diskrepanz","nomuvofiqlik"),("Implikation","nazarda tutilgan oqibat"),("Präzisierung","aniqlashtirish"),("Argumentation","dalillash")],
    "C2": [("Dissonanz","nomuvofiqlik"),("Präzision","aniqlik"),("Nuance","nozik farq"),("Subtilität","noziklik"),("Eloquenz","ravon nutq"),("Kongruenz","moslik"),("Divergenz","farqlanish"),("Kohärenz","mantiqiy bog'liqlik"),("Ambiguität","ikki ma'nolilik"),("Reflexivität","o'z-o'zini tahlil qilish")],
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
    "A1": "O'zingizni tanishtirish, oila, ovqat, ish va kundalik hayot haqida gapirish.",
    "A2": "Sayohat, salomatlik, xarid, uchrashuvlar va kundalik muammolar haqida gapirish.",
    "B1": "Fikr bildirish, tajriba haqida so'zlash, rejalar va oddiy dalillar.",
    "B2": "Jamiyat, ish, ta'lim, atrof-muhit va mavhum mavzularni muhokama qilish.",
    "C1": "Murakkab matnlarni tushunish, tuzilgan dalillar yozish va ravon gapirish.",
    "C2": "Nozik ma'noli matnlarni tushunish, fikrni aniq ifodalash va murakkab mavzularni muhokama qilish.",
}

users = {}


def get_user(user_id):
    if user_id not in users:
        users[user_id] = {"level": "A1", "xp": 0, "streak": 0, "last_active": None, "premium": False}
    return users[user_id]


def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📚 Kunlik dars", callback_data="lesson")],
        [InlineKeyboardButton("🔤 Yangi so'zlar", callback_data="vocab")],
        [InlineKeyboardButton("🧠 Grammatika testi", callback_data="grammar")],
        [InlineKeyboardButton("📊 Mening natijam", callback_data="progress")],
        [InlineKeyboardButton("⭐ Premium", callback_data="premium")],
        [InlineKeyboardButton("🌍 Darajani o'zgartirish", callback_data="change_level")],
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
        "🇩🇪 DeutschMaster botiga xush kelibsiz!\n\nNemis tilini A1 dan C2 gacha kunlik darslar bilan o'rganing.\n\nDarajangizni tanlang:",
        reply_markup=level_menu(),
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🇩🇪 DeutschMaster boti\n\nBuyruqlar:\n/start — Botni ishga tushirish\n/help — Yordam\n\nDarajangizni tanlab, tugmalar orqali nemis tilini mashq qiling."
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
            f"✅ Tanlangan daraja: {level}\n\n🎯 Bugungi yo'nalish: {DAILY_LESSON[level]}\n\nNima qilmoqchisiz?",
            reply_markup=main_menu(),
        )

    elif data == "change_level":
        await query.edit_message_text("🌍 Nemis tili darajangizni tanlang:", reply_markup=level_menu())

    elif data == "lesson":
        level = user["level"]
        word, meaning = random.choice(VOCABULARY[level])
        user["xp"] += 10
        await query.edit_message_text(
            f"📚 Kunlik dars — {level}\n\n🎯 Bugungi yo'nalish:\n{DAILY_LESSON[level]}\n\n🔤 Yangi so'z:\n{word} — {meaning}\n\nAjoyib! +10 XP",
            reply_markup=main_menu(),
        )

    elif data == "vocab":
        level = user["level"]
        word, meaning = random.choice(VOCABULARY[level])
        user["xp"] += 5
        await query.edit_message_text(
            f"🔤 Yangi so'zlar — {level}\n\n{word} = {meaning}\n\nShu so'z bilan bitta gap tuzib ko'ring. +5 XP",
            reply_markup=main_menu(),
        )

    elif data == "grammar":
        level = user["level"]
        question, options, correct = random.choice(GRAMMAR[level])
        await query.edit_message_text(
            f"🧠 Grammatika testi — {level}\n\n{question}\n\nTo'g'ri javobni tanlang:",
            reply_markup=quiz_keyboard(options, correct),
        )

    elif data.startswith("ans:"):
        _, chosen, correct = data.split(":")
        chosen, correct = int(chosen), int(correct)
        if chosen == correct:
            user["xp"] += 10
            text = f"✅ To'g'ri! +10 XP\n\nUmumiy XP: {user['xp']}"
        else:
            text = f"❌ Xato. To'g'ri javob: {chr(65+correct)}\n\nUmumiy XP: {user['xp']}"
        await query.edit_message_text(text, reply_markup=main_menu())

    elif data == "progress":
        await query.edit_message_text(
            f"📊 Sizning natijangiz\n\nDaraja: {user['level']}\nXP: {user['xp']}\nKetma-ket kun: {user['streak']}\nPremium: {'Ha' if user['premium'] else "Yo'q"}",
            reply_markup=main_menu(),
        )

    elif data == "premium":
        keyboard = [
            [InlineKeyboardButton("💳 Premium olish", url=STRIPE_PAYMENT_LINK)],
            [InlineKeyboardButton("⬅️ Orqaga", callback_data="back")],
        ]
        await query.edit_message_text(
            "⭐ DeutschMaster Premium\n\nOchiladi:\n• Cheksiz kunlik darslar\n• To'liq A1–C2 kursi\n• Ko'proq so'z va grammatika\n• AI yozma ish tekshiruvi\n• Nutq mashqlari\n• Imtihon simulyatsiyasi\n• Shaxsiy o'quv rejasi\n\nNarxi: $4.99 / oy",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    elif data == "back":
        await query.edit_message_text("🇩🇪 DeutschMaster boti\n\nNima qilmoqchisiz?", reply_markup=main_menu())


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
    asyncio.set_event_loop(asyncio.new_event_loop())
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
