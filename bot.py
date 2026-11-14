
import random
from datetime import date

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

BOT_TOKEN = "8941653333:AAFZ4ZWyU5GacA5zg7OLEmvmruo8xyv3Mgk"
STRIPE_PAYMENT_LINK = "https://buy.stripe.com/YOUR_PAYMENT_LINK"

LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]

VOCABULARY = {
    "A1": [("Haus","house / uy"),("Wasser","water / suv"),("Essen","food / ovqat"),("Arbeit","work / ish"),("Freund","friend / do‘st"),("Schule","school / maktab"),("Familie","family / oila"),("Auto","car / mashina"),("Buch","book / kitob"),("Stadt","city / shahar")],
    "A2": [("Termin","appointment / uchrashuv"),("Rechnung","bill / hisob"),("Umwelt","environment / atrof-muhit"),("Gesundheit","health / salomatlik"),("Reise","trip / sayohat"),("Erfahrung","experience / tajriba"),("Verkehr","traffic / transport harakati"),("Wohnung","apartment / kvartira"),("Einkauf","shopping / xarid"),("Terminplan","schedule / jadval")],
    "B1": [("Verantwortung","responsibility / mas’uliyat"),("Entscheidung","decision / qaror"),("Herausforderung","challenge / qiyinchilik"),("Verbesserung","improvement / yaxshilanish"),("Zusammenarbeit","cooperation / hamkorlik"),("Meinung","opinion / fikr"),("Vorteil","advantage / afzallik"),("Nachteil","disadvantage / kamchilik"),("Lösung","solution / yechim"),("Ziel","goal / maqsad")],
    "B2": [("Nachhaltigkeit","sustainability / barqarorlik"),("Zusammenhang","connection / bog‘liqlik"),("Auswirkung","impact / ta’sir"),("Voraussetzung","prerequisite / shart"),("Lösungsansatz","approach to a solution / yechim yo‘li"),("Entwicklung","development / rivojlanish"),("Verantwortlichkeit","accountability / javobgarlik"),("Ressource","resource / resurs"),("Herausforderung","challenge / qiyinchilik"),("Perspektive","perspective / nuqtai nazar")],
    "C1": [("Ambivalenz","ambivalence / ikkiyuzlama"),("Differenzierung","differentiation / farqlash"),("Reflexion","reflection / mulohaza"),("Konsequenz","consequence / oqibat"),("Relevanz","relevance / dolzarblik"),("Komplexität","complexity / murakkablik"),("Diskrepanz","discrepancy / nomuvofiqlik"),("Implikation","implication / nazarda tutilgan oqibat"),("Präzisierung","clarification / aniqlashtirish"),("Argumentation","argumentation / dalillash")],
    "C2": [("Dissonanz","dissonance / nomuvofiqlik"),("Präzision","precision / aniqlik"),("Nuance","nuance / nozik farq"),("Subtilität","subtlety / noziklik"),("Eloquenz","eloquence / ravon va ta’sirli gapirish"),("Kongruenz","congruence / moslik"),("Divergenz","divergence / farqlanish"),("Kohärenz","coherence / mantiqiy bog‘liqlik"),("Ambiguität","ambiguity / ikki ma’nolilik"),("Reflexivität","reflexivity / o‘z-o‘zini tahlil qilish")],
}

GRAMMAR = {
    "A1": [("Ich ___ ein Student.", ["bin","ist","sind","bist"],0),("Du ___ Deutsch.", ["sprichst","sprecht","sprechen","spricht"],0),("Das ist ___ Buch.", ["ein","eine","einen","einem"],0),("Wir ___ aus Usbekistan.", ["kommen","kommt","komme","kommst"],0)],
    "A2": [("Ich habe gestern ___.", ["gearbeitet","arbeitet","arbeiten","arbeitete"],0),("Wir ___ nach Berlin gefahren.", ["sind","haben","ist","war"],0),("Er sagt, dass er müde ___.", ["ist","sei","war","wird"],0),("Ich möchte Deutsch ___.", ["lernen","lernt","lerne","gelernt"],0)],
    "B1": [("Wenn ich mehr Zeit ___, würde ich reisen.", ["hätte","habe","hatte","haben"],0),("Das Buch, ___ ich gestern gekauft habe, ist interessant.", ["das","den","dem","der"],0),("Ich freue mich darauf, dich ___ sehen.", ["zu","um zu","dass","weil"],0),("Obwohl er krank war, ging er ___ Arbeit.", ["zur","zu der","zu","zum"],0)],
    "B2": [("Die Politik hat einen großen Einfluss ___ die Wirtschaft.", ["auf","an","über","in"],0),("Es ist wichtig, dass man Verantwortung ___.", ["übernimmt","übernehmen","übernimmt","übernimmt"],0),("___ der hohen Nachfrage wurden die Preise erhöht.", ["Aufgrund","Wegen","Trotz","Trotzdem"],0),("Er äußerte Zweifel ___ der Wirksamkeit der Maßnahme.", ["an","über","an der","über die"],0)],
    "C1": [("Die Studie legt nahe, dass der Zusammenhang ___ ist.", ["kausal","kausalen","kausalen","kausal"],0),("Die Maßnahme wurde ___ der aktuellen Lage eingeführt.", ["angesichts","trotz","wegen","aufgrund"],0),("Er sprach mit bemerkenswerter ___.", ["Präzision","Präzision","Präzision","Präzision"],0),("Die Debatte zeigte eine bemerkenswerte ___.", ["Ambivalenz","Ambivalenz","Ambivalenz","Ambivalenz"],0)],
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
        users[user_id] = {"level":"A1","xp":0,"streak":0,"last_active":None,"premium":False}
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

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_user(update.effective_user.id)
    user["streak"] = 1
    user["last_active"] = date.today().isoformat()
    await update.message.reply_text("🇩🇪 Welcome to DeutschMaster Bot!\n\nLearn German from A1 to C2 with daily lessons.\n\nChoose your level:", reply_markup=level_menu())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = get_user(update.effective_user.id)
    data = query.data
    if data.startswith("level:"):
        level = data.split(":")[1]
        user["level"] = level
        await query.edit_message_text(f"✅ Level selected: {level}\n\n🎯 Focus: {DAILY_LESSON[level]}\n\nWhat would you like to do?", reply_markup=main_menu())
    elif data == "change_level":
        await query.edit_message_text("🌍 Choose your German level:", reply_markup=level_menu())
    elif data == "lesson":
        level = user["level"]
        word, meaning = random.choice(VOCABULARY[level])
        question, options, correct_index = random.choice(GRAMMAR[level])
        user["xp"] += 10
        await query.edit_message_text(f"📚 Daily Lesson — {level}\n\n🎯 Today’s focus:\n{DAILY_LESSON[level]}\n\n🔤 New word:\n{word} — {meaning}\n\n🧠 Grammar quiz:\n{question}\n\nA) {options[0]}\nB) {options[1]}\nC) {options[2]}\nD) {options[3]}\n\n✅ Correct answer: {chr(65+correct_index)}", reply_markup=main_menu())
    elif data == "vocab":
        level = user["level"]
        word, meaning = random.choice(VOCABULARY[level])
        user["xp"] += 5
        await query.edit_message_text(f"🔤 Vocabulary — {level}\n\n{word} = {meaning}\n\nTry to make one sentence with this word.", reply_markup=main_menu())
    elif data == "grammar":
        level = user["level"]
        question, options, correct_index = random.choice(GRAMMAR[level])
        user["xp"] += 10
        await query.edit_message_text(f"🧠 Grammar Quiz — {level}\n\n{question}\n\nA) {options[0]}\nB) {options[1]}\nC) {options[2]}\nD) {options[3]}\n\n✅ Correct answer: {chr(65+correct_index)}", reply_markup=main_menu())
    elif data == "progress":
        await query.edit_message_text(f"📊 Your Progress\n\nLevel: {user['level']}\nXP: {user['xp']}\nStreak: {user['streak']} day(s)\nPremium: {'Yes' if user['premium'] else 'No'}", reply_markup=main_menu())
    elif data == "premium":
        keyboard = [[InlineKeyboardButton("💳 Upgrade to Premium", url=STRIPE_PAYMENT_LINK)],[InlineKeyboardButton("⬅️ Back", callback_data="back")]]
        await query.edit_message_text("⭐ DeutschMaster Premium\n\nUnlock:\n• Unlimited daily lessons\n• Full A1–C2 course\n• More vocabulary and grammar\n• AI writing correction\n• Speaking practice\n• Exam simulation\n• Personal study plan\n\nPrice: $4.99 / month", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "back":
        await query.edit_message_text("🇩🇪 DeutschMaster Bot\n\nWhat would you like to do?", reply_markup=main_menu())

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🇩🇪 DeutschMaster Bot\n\nCommands:\n/start — Start the bot\n/help — Show help\n\nUse the buttons to choose your level and practice German.")

def main():
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
