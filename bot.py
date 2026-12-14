

import os
import logging

from dotenv import load_dotenv

load_dotenv()

from telegram import (
    Update,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    ConversationHandler,
    filters,
)

# ==========================================
# НАСТРОЙКИ
# ==========================================

# Токен будет взят из переменной окружения Windows.
TOKEN = os.getenv("BOT_TOKEN")

# ЗАМЕНИ 123456789 на свой настоящий Telegram ID.
ADMIN_ID = 6524742747  # Замінити на свій числовий Telegram ID

# Состояния диалога
CHOOSING_CATEGORY, WRITING_MESSAGE = range(2)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

category_keyboard = ReplyKeyboardMarkup(
    [
        ["💡 Ідея"],
        ["🛠 Проблема"],
        ["📩 Інше"],
        ["❌ Скасувати"],
    ],
    resize_keyboard=True,
)

cancel_keyboard = ReplyKeyboardMarkup(
    [["❌ Скасувати"]],
    resize_keyboard=True,
)


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    context.user_data.clear()

    await update.message.reply_text(
        "👋 Вітаємо у «Голосі ліцею»!\n\n"
        "Тут ти можеш запропонувати ідею, повідомити про проблему "
        "або поділитися пропозицією.\n\n"
        "📩 Натисни «Анонімне повідомлення», щоб написати звернення.\n\n"
        ":)",
        reply_markup=ReplyKeyboardMarkup(
            [["📩 Анонімне повідомлення"]],
            resize_keyboard=True,
            one_time_keyboard=True,
        ),
    )

    return CHOOSING_CATEGORY


async def choose_category(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    choice = update.message.text

    if choice == "📩 Анонімне повідомлення":
        await update.message.reply_text(
            "Обери категорію звернення:",
            reply_markup=category_keyboard,
        )
        return CHOOSING_CATEGORY

    if choice == "❌ Скасувати":
        return await cancel(update, context)

    categories = {
        "💡 Ідея": "Ідея",
        "🛠 Проблема": "Проблема",
        "📩 Інше": "Інше звернення",
    }

    if choice not in categories:
        await update.message.reply_text(
            "Обери категорію за допомогою кнопок."
        )
        return CHOOSING_CATEGORY

    context.user_data["category"] = categories[choice]

    await update.message.reply_text(
        "✍️ Тепер напиши своє звернення одним текстовим повідомленням.\n\n"
        "Не надсилай паролі, домашню адресу та інші "
        "зайві особисті дані.\n\n"
        "Щоб скасувати, натисни кнопку «❌ Скасувати».",
        reply_markup=ReplyKeyboardMarkup([["❌ Скасувати"]], resize_keyboard=True),
    )

    return WRITING_MESSAGE


async def receive_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    message = update.message
    user = update.effective_user
    text = message.text.strip()

    if text == "❌ Скасувати":
        return await cancel(update, context)

    if not text:
        await message.reply_text(
            "Повідомлення порожнє. Напиши текст звернення."
        )
        return WRITING_MESSAGE

    category = context.user_data.get(
        "category",
        "Інше звернення",
    )
    admin_text = (
        "📨 НОВЕ ЗВЕРНЕННЯ З «ГОЛОСУ ЛІЦЕЮ»\n\n"
        f"Категорія: {category}\n"
        f"Ім’я: {user.full_name}\n"
        f"Username: @{user.username or 'не вказано'}\n"
        f"Telegram ID: {user.id}\n\n"
        f"Текст звернення:\n{text}"
    )

    try:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=admin_text,
        )

        await message.reply_text(
            "✅ Твоє звернення надіслано!\n\n"
            "Дякуємо, що допомагаєш покращувати ліцей. "
            "Можеш надіслати ще одне звернення командою /start.",
            reply_markup=ReplyKeyboardRemove(),
        )

    except Exception:
        logging.exception("Помилка надсилання адміністратору")

        await message.reply_text(
            "Не вдалося доставити повідомлення. "
            "Спробуй пізніше або повідом адміністратора про технічну помилку.",
            reply_markup=ReplyKeyboardRemove(),
        )

    context.user_data.clear()
    return ConversationHandler.END


async def cancel(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    context.user_data.clear()

    await update.message.reply_text(
        "Звернення скасовано. Щоб почати знову, надішли /start.",
        reply_markup=ReplyKeyboardRemove(),
    )

    return ConversationHandler.END


async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE,
):
    logging.error(
        "Сталася помилка під час обробки оновлення",
        exc_info=context.error,
    )


def main():
    if not TOKEN:
        raise RuntimeError(
            "Не знайдено BOT_TOKEN. "
            "Задай змінну середовища перед запуском."
        )

    app = Application.builder().token(TOKEN).build()

    conversation = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
        ],
        states={
            CHOOSING_CATEGORY: [
                MessageHandler(
                    filters.Regex("^📩 Анонімне повідомлення$"),
                    choose_category,
                ),
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    choose_category,
                ),
            ],
            WRITING_MESSAGE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_message,
                ),
            ],
        },
        fallbacks=[
            CommandHandler("start", start),
        ],
    )

    app.add_handler(conversation)
    app.add_error_handler(error_handler)
    import os
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class HealthCheckHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Bot is running!")

    def run_dummy_server():
        port = int(os.environ.get("PORT", 8080))
        server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
        server.serve_forever()

    threading.Thread(target=run_dummy_server, daemon=True).start()

    print("Бот запущено. Для зупинки натисни Ctrl+C.")
    app.run_polling()


if __name__ == "__main__":
    main()
