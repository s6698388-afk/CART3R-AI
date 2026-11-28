import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
from openai import OpenAI

load_dotenv()
logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

if not BOT_TOKEN or not API_KEY:
    raise RuntimeError("Set TELEGRAM_BOT_TOKEN and OPENAI_API_KEY in .env")

client = OpenAI(api_key=API_KEY)
history = {}

SYSTEM = """Siz CART3R AI nomli yordamchisiz. O'zbekcha va ruscha gaplashing.
Foydalanuvchi ruscha yoki boshqa tilda matn yuborsa, o'zbekchaga tarjima qiling.
Agar foydalanuvchi tarjima yo'nalishini aniq so'rasa, aynan shu yo'nalishda tarjima qiling.
Qisqa, aniq va tabiiy javob bering."""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! Men CART3R AI 🤖\nO‘zbekcha va ruscha tarjima hamda suhbat uchun tayyorman."
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("/start — boshlash\n/reset — suhbat tarixini tozalash\n/help — yordam")

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    history.pop(update.effective_user.id, None)
    await update.message.reply_text("Suhbat tarixi tozalandi.")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    messages = history.setdefault(uid, [])
    messages.append({"role": "user", "content": update.message.text})
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": SYSTEM}] + messages[-12:],
            temperature=0.5,
        )
        answer = response.choices[0].message.content or "Kechirasiz, javob tayyorlay olmadim."
        messages.append({"role": "assistant", "content": answer})
        history[uid] = messages[-12:]
        await update.message.reply_text(answer)
    except Exception:
        logging.exception("OpenAI request failed")
        await update.message.reply_text("Xatolik yuz berdi. Birozdan keyin urinib ko‘ring.")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    app.run_polling()

if __name__ == "__main__":
    main()
