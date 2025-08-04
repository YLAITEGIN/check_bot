import logging
import gspread
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# === НАСТРОЙКИ ===
TELEGRAM_TOKEN = '8346315600:AAGmgCScElmBX00tBS5uZY3XuweTACxRtbI'
SHEET_ID = '157AcAUfTS6yru220JLB_65ehv58OjAwe7vYPngWJiXY'
CREDENTIALS_FILE = 'credentials.json'

# === ЛОГИ ===
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# === ПОДКЛЮЧЕНИЕ К GOOGLE SHEETS ===
gc = gspread.service_account(filename=CREDENTIALS_FILE)
sheet = gc.open_by_key(SHEET_ID)
whitelist = sheet.sheet1  # Лист с номерами
logsheet = sheet.worksheet("Логи")  # Лист для логов

# === ОБРАБОТКА СООБЩЕНИЙ ===
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().upper()
    values = whitelist.get_all_records()

    for row in values:
        if row['Гос. номер'].strip().upper() == text and row['Статус'].strip().lower() == 'активен':
            msg = (
                f"✅ Допуск разрешён\n"
                f"📌 База: {row['Название базы']}\n"
                f"📅 Срок действия: {row['Срок действия']}\n"
                f"📄 Статус: {row['Статус']}"
            )
            result = "Допущен"
            break
    else:
        msg = "❌ Допуск запрещён. Техника не найдена в вайт-листе или статус неактивен."
        result = "Отклонён"

    await update.message.reply_text(msg)

    # === ЛОГИРОВАНИЕ ===
    logsheet.append_row([
        datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
        text,
        row['Название базы'] if 'row' in locals() else '',
        row['Статус'] if 'row' in locals() else '',
        result
    ])

# === СТАРТ ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Отправь гос. номер (например: 01KG001ABU), чтобы проверить допуск.")

# === ЗАПУСК БОТА ===
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == '__main__':
    main()
