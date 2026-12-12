import os
import json
import random
import sqlite3
import asyncio
import threading
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from zoneinfo import ZoneInfo

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
STRIPE_PAYMENT_LINK = os.environ.get("STRIPE_PAYMENT_LINK", "")


def premium_enabled():
    link = STRIPE_PAYMENT_LINK.strip()
    return link.startswith("http") and "YOUR_PAYMENT_LINK" not in link
TIMEZONE = os.environ.get("TZ", "Asia/Tashkent")

CHANNEL_USERNAME = os.environ.get("CHANNEL_USERNAME", "@nemischiskiy")
CHANNEL_LINK = os.environ.get("CHANNEL_LINK", "https://t.me/nemischiskiy")

LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]

VOCABULARY = {
    "A1": [("Haus","uy"),("Wasser","suv"),("Essen","ovqat"),("Arbeit","ish"),("Freund","do'st"),("Schule","maktab"),("Familie","oila"),("Auto","mashina"),("Buch","kitob"),("Stadt","shahar"),("Tisch","stol"),("Stuhl","stul"),("Tür","eshik"),("Fenster","deraza"),("Brot","non"),("Milch","sut"),("Kaffee","qahva"),("Apfel","olma"),("Kind","bola"),("Mann","erkak"),("Frau","ayol"),("Tag","kun"),("Nacht","tun"),("Zeit","vaqt"),("Geld","pul"),("Straße","ko'cha"),("Zimmer","xona"),("Kleidung","kiyim"),("Wetter","ob-havo"),("Sonne","quyosh")],
    "A2": [("Termin","uchrashuv"),("Rechnung","hisob"),("Umwelt","atrof-muhit"),("Gesundheit","salomatlik"),("Reise","sayohat"),("Erfahrung","tajriba"),("Verkehr","transport"),("Wohnung","kvartira"),("Einkauf","xarid"),("Terminplan","jadval"),("Bahn","temir yo'l"),("Flughafen","aeroport"),("Fahrkarte","chipta"),("Hotel","mehmonxona"),("Krankheit","kasallik"),("Arzt","shifokor"),("Medikament","dori"),("Versicherung","sug'urta"),("Vertrag","shartnoma"),("Konto","hisob raqami"),("Preis","narx"),("Rabatt","chegirma"),("Lieferung","yetkazib berish"),("Nachricht","xabar"),("Anruf","qo'ng'iroq"),("Besprechung","majlis"),("Kollege","hamkasb"),("Bewerbung","ishga ariza"),("Erlaubnis","ruxsat"),("Entschuldigung","uzr")],
    "B1": [("Verantwortung","mas'uliyat"),("Entscheidung","qaror"),("Herausforderung","qiyinchilik"),("Verbesserung","yaxshilanish"),("Zusammenarbeit","hamkorlik"),("Meinung","fikr"),("Vorteil","afzallik"),("Nachteil","kamchilik"),("Lösung","yechim"),("Ziel","maqsad"),("Erfahrungsaustausch","tajriba almashinuvi"),("Veränderung","o'zgarish"),("Möglichkeit","imkoniyat"),("Bedingung","shart"),("Zusammenhang","bog'liqlik"),("Unterschied","farq"),("Einfluss","ta'sir"),("Gesellschaft","jamiyat"),("Bildung","ta'lim"),("Umgebung","muhit"),("Gewohnheit","odat"),("Einstellung","munosabat"),("Fähigkeit","qobiliyat"),("Kenntnis","bilim"),("Wahrnehmung","idrok"),("Bereitschaft","tayyorlik"),("Unterstützung","qo'llab-quvvatlash"),("Anforderung","talab"),("Ausbildung","kasb ta'limi"),("Beruf","kasb")],
    "B2": [("Nachhaltigkeit","barqarorlik"),("Zusammenhang","bog'liqlik"),("Auswirkung","ta'sir"),("Voraussetzung","shart"),("Lösungsansatz","yechim yo'li"),("Entwicklung","rivojlanish"),("Verantwortlichkeit","javobgarlik"),("Ressource","resurs"),("Perspektive","nuqtai nazar"),("Analyse","tahlil"),("Wirtschaft","iqtisodiyot"),("Gesellschaft","jamiyat"),("Bildungssystem","ta'lim tizimi"),("Arbeitsmarkt","mehnat bozori"),("Infrastruktur","infratuzilma"),("Investition","investitsiya"),("Produktivität","unumdorlik"),("Wettbewerb","raqobat"),("Verbraucher","iste'molchi"),("Angebot","taklif"),("Nachfrage","talab"),("Maßnahme","chora"),("Strategie","strategiya"),("Verfahren","jarayon"),("Ergebnis","natija"),("Begründung","asoslash"),("Bewertung","baholash"),("Einschätzung","taxmin"),("Tendenz","tendensiya"),("Verhältnis","nisbat")],
    "C1": [("Ambivalenz","ikkiyuzlamalik"),("Differenzierung","farqlash"),("Reflexion","mulohaza"),("Konsequenz","oqibat"),("Relevanz","dolzarblik"),("Komplexität","murakkablik"),("Diskrepanz","nomuvofiqlik"),("Implikation","nazarda tutilgan oqibat"),("Präzisierung","aniqlashtirish"),("Argumentation","dalillash"),("Kohärenz","mantiqiy bog'liqlik"),("Transparenz","shaffoflik"),("Legitimität","qonuniylik"),("Plausibilität","ishonchlilik"),("Kontinuität","davomiylik"),("Interdependenz","o'zaro bog'liqlik"),("Kompetenz","kompetensiya"),("Restriktion","cheklov"),("Dynamik","dinamika"),("Tragweite","ahamiyat doirasi"),("Verflechtung","chambarchas bog'liqlik"),("Gegenüberstellung","qiyoslash"),("Schlussfolgerung","xulosa"),("Auslegung","talqin"),("Zuspitzung","keskinlashtirish"),("Relativierung","nisbiylashtirish"),("Konvergenz","yaqinlashuv"),("Divergenz","uzoqlashuv"),("Prämisse","asosiy shart"),("Synthese","sintez")],
    "C2": [("Dissonanz","nomuvofiqlik"),("Präzision","aniqlik"),("Nuance","nozik farq"),("Subtilität","noziklik"),("Eloquenz","ravon nutq"),("Kongruenz","moslik"),("Divergenz","farqlanish"),("Kohärenz","mantiqiy bog'liqlik"),("Ambiguität","ikki ma'nolilik"),("Reflexivität","o'z-o'zini tahlil qilish"),("Idiosynkrasie","o'ziga xos xususiyat"),("Persiflage","kinoyali masxara"),("Resonanz","aks sado"),("Stringenz","izchillik"),("Diskurs","nutqiy munozara"),("Paradigma","paradigma"),("Konnotation","qo'shimcha ma'no"),("Denotation","to'g'ridan-to'g'ri ma'no"),("Prägnanz","lo'ndalik"),("Evidenz","dalil asoslilik"),("Kausalität","sababiy bog'liqlik"),("Kontingenz","tasodifiylik"),("Heterogenität","turli xillik"),("Affinität","yaqinlik"),("Disposition","moyillik"),("Konstitution","tuzilma"),("Verifikation","tekshirib tasdiqlash"),("Falsifikation","rad etish"),("Antinomie","qarama-qarshilik"),("Synergie","hamkor ta'sir")],}

GRAMMAR = {
    "A1": [("Ich ___ ein Student.", ["bin","ist","sind","bist"], 0),("Du ___ Deutsch.", ["sprichst","sprecht","sprechen","spricht"], 0),("Das ist ___ Buch.", ["ein","eine","einen","einem"], 0),("Wir ___ aus Usbekistan.", ["kommen","kommt","komme","kommst"], 0),("Sie ___ Lehrerin.", ["ist","sind","bist","seid"], 0),("Ich habe ___ Apfel.", ["einen","ein","eine","einem"], 0),("___ heißt du?", ["Wie","Was","Wo","Wer"], 0),("Er ___ 20 Jahre alt.", ["ist","hat","sind","habe"], 0)],
    "A2": [("Ich habe gestern ___.", ["gearbeitet","arbeitet","arbeiten","arbeitete"], 0),("Wir ___ nach Berlin gefahren.", ["sind","haben","ist","war"], 0),("Er sagt, dass er müde ___.", ["ist","sei","war","wird"], 0),("Ich möchte Deutsch ___.", ["lernen","lernt","lerne","gelernt"], 0),("___ du gestern im Kino?", ["Warst","Wart","Bist","Hast"], 0),("Ich ___ einen neuen Job.", ["suche","suchst","sucht","suchen"], 0),("Das ist der Mann, ___ ich kenne.", ["den","dem","der","das"], 0),("Wenn es regnet, ___ ich zu Hause.", ["bleibe","bleiben","bleibst","bleibt"], 0)],
    "B1": [("Wenn ich mehr Zeit ___, würde ich reisen.", ["hätte","habe","hatte","haben"], 0),("Das Buch, ___ ich gestern gekauft habe, ist interessant.", ["das","den","dem","der"], 0),("Ich freue mich darauf, dich ___ sehen.", ["zu","um zu","dass","weil"], 0),("Obwohl er krank war, ging er ___ Arbeit.", ["zur","zu der","zu","zum"], 0),("Ich habe vergessen, die Tür ___.", ["zu schließen","schließen","geschlossen","schloss"], 0),("Er tut so, ___ er alles wüsste.", ["als","wie","dass","ob"], 0),("___ ich Zeit habe, lese ich Bücher.", ["Wenn","Dass","Ob","Weil"], 0),("Sie hat mir gesagt, ___ sie kommt.", ["dass","ob","weil","damit"], 0)],
    "B2": [("Die Politik hat einen großen Einfluss ___ die Wirtschaft.", ["auf","an","über","in"], 0),("Es ist wichtig, dass man Verantwortung ___.", ["übernimmt","übernehmen","übernahm","übernommen"], 0),("___ der hohen Nachfrage wurden die Preise erhöht.", ["Aufgrund","Wegen","Trotz","Trotzdem"], 0),("Er äußerte Zweifel ___ der Wirksamkeit der Maßnahme.", ["an","über","an der","über die"], 0),("Die Studie, ___ Ergebnisse veröffentlicht wurden, ist umstritten.", ["deren","dessen","denen","die"], 0),("Je mehr man lernt, ___ besser versteht man.", ["desto","umso","je","so"], 0),("Es wird davon ausgegangen, ___ die Preise steigen.", ["dass","ob","weil","damit"], 0),("Trotz ___ Regens gingen wir spazieren.", ["des","dem","der","den"], 0)],
    "C1": [("Die Studie legt nahe, dass der Zusammenhang ___ ist.", ["kausal","kausalen","kausale","kausaler"], 0),("Die Maßnahme wurde ___ der aktuellen Lage eingeführt.", ["angesichts","trotz","wegen","aufgrund"], 0),("Er sprach mit bemerkenswerter ___.", ["Präzision","Präzision","Präzision","Präzision"], 0),("Die Debatte zeigte eine bemerkenswerte ___.", ["Ambivalenz","Ambivalenz","Ambivalenz","Ambivalenz"], 0),("___ man die Ergebnisse vergleicht, fallen Unterschiede auf.", ["Wenn","Als","Ob","Dass"], 0),("Die These lässt sich ___ empirische Daten stützen.", ["durch","von","mit","über"], 0),("Es handelt sich ___ ein komplexes Problem.", ["um","für","auf","an"], 0),("Die Ergebnisse sind ___ zu interpretieren.", ["vorsichtig","vorsichtige","vorsichtigen","vorsichtiger"], 0)],
    "C2": [("Seine Argumentation war äußerst ___.", ["differenziert","differenziert","differenziert","differenziert"], 0),("Die Debatte zeigte eine bemerkenswerte ___.", ["Ambivalenz","Ambivalenz","Ambivalenz","Ambivalenz"], 0),("Er sprach mit bemerkenswerter ___.", ["Präzision","Präzision","Präzision","Präzision"], 0),("Der Text zeichnet sich durch hohe ___ aus.", ["Kohärenz","Kohärenz","Kohärenz","Kohärenz"], 0),("___ der widersprüchlichen Befunde bleibt die Frage offen.", ["Angesichts","Trotz","Wegen","Aufgrund"], 0),("Die Prämisse ___ sich kaum empirisch belegen.", ["lässt","lassen","lässt","lässt"], 0),("Seine Ausführungen sind ___ Nuancen reich.", ["an","von","mit","über"], 0),("Es bedarf einer ___ Analyse der Daten.", ["sorgfältigen","sorgfältige","sorgfältiger","sorgfältigem"], 0)],}

def start_health_server():
    """Render Web Service uchun port ochadi."""
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    port = int(os.environ.get("PORT", 10000))

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"DeutschMaster bot is running")

        def log_message(self, format, *args):
            return

    def serve():
        try:
            server = HTTPServer(("0.0.0.0", port), Handler)
            print(f"Health server listening on port {port}")
            server.serve_forever()
        except Exception as e:
            print("Health server error:", e)

    threading.Thread(target=serve, daemon=True).start()


def load_extra_vocab():
    path = os.environ.get("VOCAB_PATH", "vocab.json")
    if not os.path.exists(path):
        print("Vocab file not found:", path)
        return
    try:
        with open(path, encoding="utf-8") as f:
            extra = json.load(f)
    except Exception as e:
        print("Vocab load error:", e)
        return
    added = 0
    for lvl, items in extra.items():
        if lvl not in VOCABULARY:
            continue
        existing = {w for w, _ in VOCABULARY[lvl]}
        for item in items:
            de, uz = item.get("de"), item.get("uz")
            if de and uz and de not in existing:
                VOCABULARY[lvl].append((de, uz))
                existing.add(de)
                added += 1
    print(f"Vocabulary loaded: +{added} words, total {sum(len(v) for v in VOCABULARY.values())}")


DAILY_LESSON = {
    "A1": "O'zingizni tanishtirish, oila, ovqat, ish va kundalik hayot haqida gapirish.",
    "A2": "Sayohat, salomatlik, xarid, uchrashuvlar va kundalik muammolar haqida gapirish.",
    "B1": "Fikr bildirish, tajriba haqida so'zlash, rejalar va oddiy dalillar.",
    "B2": "Jamiyat, ish, ta'lim, atrof-muhit va mavhum mavzularni muhokama qilish.",
    "C1": "Murakkab matnlarni tushunish, tuzilgan dalillar yozish va ravon gapirish.",
    "C2": "Nozik ma'noli matnlarni tushunish, fikrni aniq ifodalash va murakkab mavzularni muhokama qilish.",
}

DB_PATH = os.environ.get("DB_PATH", "deutschmaster.db")
REVIEW = {}


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                level TEXT DEFAULT 'A1',
                xp INTEGER DEFAULT 0,
                streak INTEGER DEFAULT 0,
                last_active TEXT,
                premium INTEGER DEFAULT 0,
                reminder_hour INTEGER DEFAULT -1
            )
            """
        )


def get_user(user_id):
    with db() as conn:
        row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        if row is None:
            conn.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
            row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
    return dict(row)


def save_user(user):
    with db() as conn:
        conn.execute(
            "UPDATE users SET level=?, xp=?, streak=?, last_active=?, premium=?, reminder_hour=? WHERE user_id=?",
            (user["level"], user["xp"], user["streak"], user["last_active"], user["premium"], user["reminder_hour"], user["user_id"]),
        )


def add_xp(user, amount):
    user["xp"] += amount
    save_user(user)


def touch(user):
    today = date.today().isoformat()
    if user["last_active"] == today:
        return
    if user["last_active"]:
        try:
            last = date.fromisoformat(user["last_active"])
            user["streak"] = user["streak"] + 1 if (date.today() - last).days == 1 else 1
        except ValueError:
            user["streak"] = 1
    else:
        user["streak"] = 1
    user["last_active"] = today
    save_user(user)


def main_menu():
    rows = [
        [InlineKeyboardButton("\U0001F4DA Kunlik dars", callback_data="lesson")],
        [InlineKeyboardButton("\U0001F524 Yangi so'zlar", callback_data="vocab")],
        [InlineKeyboardButton("\U0001F9E0 Grammatika testi", callback_data="grammar")],
        [InlineKeyboardButton("\U0001F501 So'zlarni takrorlash", callback_data="review")],
        [InlineKeyboardButton("\U0001F4CA Mening natijam", callback_data="progress")],
        [InlineKeyboardButton("\U0001F514 Eslatma", callback_data="reminder")],
    ]
    if premium_enabled():
        rows.append([InlineKeyboardButton("\u2B50 Premium", callback_data="premium")])
    rows.append([InlineKeyboardButton("\U0001F30D Darajani o'zgartirish", callback_data="change_level")])
    return InlineKeyboardMarkup(rows)


def level_menu():
    return InlineKeyboardMarkup([[InlineKeyboardButton(l, callback_data=f"level:{l}")] for l in LEVELS])


def quiz_keyboard(options, correct):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"{chr(65+i)}) {opt}", callback_data=f"ans:{i}:{correct}")]
        for i, opt in enumerate(options)
    ])


def subscription_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("\U0001F4E2 Kanalga a'zo bo'lish", url=CHANNEL_LINK)],
        [InlineKeyboardButton("\u2705 A'zo bo'ldim, tekshirish", callback_data="check_sub")],
    ])


async def is_subscribed(context, user_id):
    try:
        member = await context.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ("member", "administrator", "creator")
    except Exception:
        return False


SUB_TEXT = (
    "\U0001F512 Botdan foydalanish uchun avval kanalimizga a'zo bo'ling.\n\n"
    "1\uFE0F\u20E3 Quyidagi tugma orqali kanalga o'ting\n"
    "2\uFE0F\u20E3 \u201CA'zo bo'lish\u201D tugmasini bosing\n"
    "3\uFE0F\u20E3 Keyin \u201CA'zo bo'ldim, tekshirish\u201D ni bosing"
)


def review_keyboard(options):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(opt, callback_data=f"rev:{i}")] for i, opt in enumerate(options)
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_user(update.effective_user.id)
    touch(user)
    if not await is_subscribed(context, update.effective_user.id):
        await update.message.reply_text(SUB_TEXT, reply_markup=subscription_keyboard())
        return
    await update.message.reply_text(
        "\U0001F1E9\U0001F1EA DeutschMaster botiga xush kelibsiz!\n\nNemis tilini A1 dan C2 gacha kunlik darslar bilan o'rganing.\n\nDarajangizni tanlang:",
        reply_markup=level_menu(),
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "\U0001F1E9\U0001F1EA DeutschMaster boti\n\n/start \u2014 Boshlash\n/help \u2014 Yordam\n\nDarajani tanlang va tugmalar orqali mashq qiling. Natijangiz saqlanadi."
    )


def start_review(user_id, level):
    words = random.sample(VOCABULARY[level], min(10, len(VOCABULARY[level])))
    REVIEW[user_id] = {"words": words, "index": 0, "score": 0, "options": None}
    return build_review(user_id, level)


def build_review(user_id, level):
    state = REVIEW[user_id]
    word, meaning = state["words"][state["index"]]
    pool = [m for _, m in VOCABULARY[level] if m != meaning]
    options = random.sample(pool, min(3, len(pool))) + [meaning]
    random.shuffle(options)
    state["options"] = options
    return (
        f"\U0001F501 Takrorlash \u2014 {level}\n\nSavol {state['index']+1}/{len(state['words'])}\n\n"
        f"\u201C{word}\u201D so'zining tarjimasi qaysi?\n\nTo'g'ri javobni tanlang:"
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = get_user(update.effective_user.id)
    data = query.data
    level = user["level"]

    if data != "check_sub" and not await is_subscribed(context, update.effective_user.id):
        await query.edit_message_text(SUB_TEXT, reply_markup=subscription_keyboard())
        return

    if data == "check_sub":
        if await is_subscribed(context, update.effective_user.id):
            await query.edit_message_text(
                "\u2705 Rahmat! Endi botdan to'liq foydalanishingiz mumkin.\n\nDarajangizni tanlang:",
                reply_markup=level_menu(),
            )
        else:
            await query.answer("Siz hali kanalga a'zo bo'lmadingiz.", show_alert=True)
        return

    if data.startswith("level:"):
        user["level"] = data.split(":")[1]
        save_user(user)
        await query.edit_message_text(
            f"\u2705 Tanlangan daraja: {user['level']}\n\n\U0001F3AF Bugungi yo'nalish: {DAILY_LESSON[user['level']]}\n\nNima qilmoqchisiz?",
            reply_markup=main_menu(),
        )

    elif data == "change_level":
        await query.edit_message_text("\U0001F30D Nemis tili darajangizni tanlang:", reply_markup=level_menu())

    elif data == "lesson":
        touch(user)
        word, meaning = random.choice(VOCABULARY[level])
        add_xp(user, 10)
        await query.edit_message_text(
            f"\U0001F4DA Kunlik dars \u2014 {level}\n\n\U0001F3AF Yo'nalish:\n{DAILY_LESSON[level]}\n\n\U0001F524 Yangi so'z:\n{word} \u2014 {meaning}\n\n+10 XP \u2022 Ketma-ket kun: {user['streak']}",
            reply_markup=main_menu(),
        )

    elif data == "vocab":
        word, meaning = random.choice(VOCABULARY[level])
        add_xp(user, 5)
        await query.edit_message_text(
            f"\U0001F524 Yangi so'zlar \u2014 {level}\n\n{word} = {meaning}\n\nShu so'z bilan bitta gap tuzib ko'ring. +5 XP",
            reply_markup=main_menu(),
        )

    elif data == "grammar":
        question, options, correct = random.choice(GRAMMAR[level])
        await query.edit_message_text(
            f"\U0001F9E0 Grammatika testi \u2014 {level}\n\n{question}\n\nTo'g'ri javobni tanlang:",
            reply_markup=quiz_keyboard(options, correct),
        )

    elif data.startswith("ans:"):
        _, chosen, correct = data.split(":")
        chosen, correct = int(chosen), int(correct)
        if chosen == correct:
            add_xp(user, 10)
            text = f"\u2705 To'g'ri! +10 XP\n\nUmumiy XP: {user['xp']}"
        else:
            text = f"\u274C Xato. To'g'ri javob: {chr(65+correct)}\n\nUmumiy XP: {user['xp']}"
        await query.edit_message_text(text, reply_markup=main_menu())

    elif data == "review":
        await query.edit_message_text(start_review(user["user_id"], level), reply_markup=review_keyboard(REVIEW[user["user_id"]]["options"]))

    elif data.startswith("rev:"):
        state = REVIEW.get(user["user_id"])
        if not state:
            await query.edit_message_text("Takrorlash tugadi. Qaytadan boshlang.", reply_markup=main_menu())
            return
        chosen = int(data.split(":")[1])
        correct_meaning = state["words"][state["index"]][1]
        if state["options"][chosen] == correct_meaning:
            state["score"] += 1
            add_xp(user, 10)

        state["index"] += 1
        if state["index"] >= len(state["words"]):
            score, total = state["score"], len(state["words"])
            del REVIEW[user["user_id"]]
            await query.edit_message_text(
                f"\U0001F3C1 Takrorlash tugadi!\n\nNatija: {score}/{total}\nXP: {user['xp']}\n\nDavom eting!",
                reply_markup=main_menu(),
            )
        else:
            await query.edit_message_text(build_review(user["user_id"], level), reply_markup=review_keyboard(state["options"]))

    elif data == "progress":
        await query.edit_message_text(
            f"\U0001F4CA Sizning natijangiz\n\nDaraja: {user['level']}\nXP: {user['xp']}\nKetma-ket kun: {user['streak']}\nPremium: {'Ha' if user['premium'] else 'Yo\'q'}",
            reply_markup=main_menu(),
        )

    elif data == "reminder":
        hours = [6, 9, 12, 15, 18, 21]
        rows = [[InlineKeyboardButton(f"{h:02d}:00", callback_data=f"rem:{h}") for h in hours[:3]],
                [InlineKeyboardButton(f"{h:02d}:00", callback_data=f"rem:{h}") for h in hours[3:]],
                [InlineKeyboardButton("\U0001F515 O'chirish", callback_data="rem:-1")]]
        state = "yoqilgan" if user["reminder_hour"] >= 0 else "o'chirilgan"
        await query.edit_message_text(
            f"\U0001F514 Kunlik eslatma: {state}\n\nQaysi vaqtda eslatma yuborilsin?",
            reply_markup=InlineKeyboardMarkup(rows),
        )

    elif data.startswith("rem:"):
        hour = int(data.split(":")[1])
        user["reminder_hour"] = hour
        save_user(user)
        text = "\U0001F515 Eslatma o'chirildi." if hour < 0 else f"\u2705 Har kuni {hour:02d}:00 da eslatma yuboriladi."
        await query.edit_message_text(text, reply_markup=main_menu())

    elif data == "premium":
        if not premium_enabled():
            await query.edit_message_text("Premium tez orada ishga tushadi.", reply_markup=main_menu())
            return
        keyboard = [
            [InlineKeyboardButton("\U0001F4B3 Premium olish", url=STRIPE_PAYMENT_LINK)],
            [InlineKeyboardButton("\u2B05\uFE0F Orqaga", callback_data="back")],
        ]
        await query.edit_message_text(
            "\u2B50 DeutschMaster Premium\n\nOchiladi:\n\u2022 Cheksiz kunlik darslar\n\u2022 To'liq A1\u2013C2 kursi\n\u2022 Ko'proq so'z va grammatika\n\u2022 AI yozma ish tekshiruvi\n\u2022 Nutq mashqlari\n\u2022 Imtihon simulyatsiyasi\n\u2022 Shaxsiy o'quv rejasi\n\nNarxi: $4.99 / oy",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    elif data == "back":
        await query.edit_message_text("\U0001F1E9\U0001F1EA DeutschMaster boti\n\nNima qilmoqchisiz?", reply_markup=main_menu())


async def send_reminders(bot):
    now = datetime.now(ZoneInfo(TIMEZONE))
    today = now.date().isoformat()
    with db() as conn:
        rows = conn.execute(
            "SELECT user_id FROM users WHERE reminder_hour = ? AND (last_active IS NULL OR last_active != ?)",
            (now.hour, today),
        ).fetchall()
    for row in rows:
        try:
            await bot.send_message(
                row["user_id"],
                "\U0001F514 Bugungi nemis tili darsingizni unutmadingizmi?\n\n\U0001F4DA /start bosib davom eting!",
            )
        except Exception:
            pass


async def reminder_loop(app):
    while True:
        try:
            await send_reminders(app.bot)
        except Exception as e:
            print("Reminder error:", e)
        await asyncio.sleep(3600)


async def post_init(app):
    app.create_task(reminder_loop(app))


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
    init_db()
    load_extra_vocab()
    start_health_server()
    threading.Thread(target=run_server, daemon=True).start()
    application = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_handler))
    print("Bot started...")
    application.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
