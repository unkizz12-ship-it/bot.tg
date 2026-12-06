
import json
import os

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

from dotenv import load_dotenv
load_dotenv()

# ============== JSON DATABASE ==============

FILE_NAME = "users.json"


def load_users():
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            json.dump({}, file, ensure_ascii=False, indent=2)
        return {}

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            return json.load(file)

    except json.JSONDecodeError:
        print("Ошибка JSON! Проверь файл users.json.")
        return {}


def save_users():
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(
            users_data,
            file,
            ensure_ascii=False,
            indent=2
        )


users_data = load_users()


# ============== KEYBOARD ==============

keyboard = ReplyKeyboardMarkup(
    [
        ["✏️ Сохранить данные"],
        ["👤 Мой профиль"],
        ["❓ Помощь"]
    ],
    resize_keyboard=True
)


# ============== START ==============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "👋 Привет! Добро пожаловать!\n\n"
        "Я бот, который запоминает твои интересы!\n\n"
        "Что будем делать? 👇",
        reply_markup=keyboard
    )


# ============== SAVE DATA ==============

GAME, SPORT, ANIMAL = range(3)


async def ask_game(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "🎮 Введи свою любимую игру:"
    )

    return GAME


async def get_game(update: Update, context: ContextTypes.DEFAULT_TYPE):

    game = update.message.text.strip()

    if not game:
        await update.message.reply_text("Введи название игры:")
        return GAME

    context.user_data["game"] = game

    await update.message.reply_text(
        "⚽ Теперь введи свой любимый спорт:"
    )

    return SPORT


async def get_sport(update: Update, context: ContextTypes.DEFAULT_TYPE):

    sport = update.message.text.strip()

    if not sport:
        await update.message.reply_text("Введи название спорта:")
        return SPORT

    context.user_data["sport"] = sport

    await update.message.reply_text(
        "🐶 Теперь введи своё любимое животное:"
    )

    return ANIMAL


async def get_animal(update: Update, context: ContextTypes.DEFAULT_TYPE):

    animal = update.message.text.strip()

    if not animal:
        await update.message.reply_text("Введи животное:")
        return ANIMAL

    user_id = str(update.effective_user.id)

    game = context.user_data["game"]
    sport = context.user_data["sport"]

    users_data[user_id] = {
        "game": game,
        "sport": sport,
        "animal": animal
    }

    # Сохраняем в JSON
    save_users()

    await update.message.reply_text(
        "✅ Данные сохранены!\n\n"
        f"🎮 Игра: {game}\n"
        f"⚽ Спорт: {sport}\n"
        f"🐶 Животное: {animal}\n\n"
        "Что дальше? 👇",
        reply_markup=keyboard
    )

    return ConversationHandler.END


# ============== PROFILE ==============

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = str(update.effective_user.id)

    user = users_data.get(user_id)

    if not user:
        await update.message.reply_text(
            "❌ Данные не найдены.\n"
            "Сначала сохраните данные.",
            reply_markup=keyboard
        )
        return

    await update.message.reply_text(
        "📋 Твой профиль:\n\n"
        f"🎮 Любимая игра: {user['game']}\n"
        f"⚽ Любимый спорт: {user['sport']}\n"
        f"🐶 Любимое животное: {user['animal']}",
        reply_markup=keyboard
    )


# ============== HELP ==============

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "❓ Помощь\n\n"
        "✏️ Сохранить данные — сохранить свои интересы.\n\n"
        "👤 Мой профиль — посмотреть сохранённые данные.\n\n"
        "Данные автоматически сохраняются в JSON!",
        reply_markup=keyboard
    )


# ============== CANCEL ==============

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "❌ Сохранение отменено.",
        reply_markup=keyboard
    )

    return ConversationHandler.END


# ============== MAIN ==============

def main():

    TOKEN = os.environ.get("TOKEN")
    app = Application.builder().token(TOKEN).build()


    conv_handler = ConversationHandler(

        entry_points=[
            MessageHandler(
                filters.Regex("^✏️ Сохранить данные$"),
                ask_game
            )
        ],

        states={

            GAME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_game
                )
            ],

            SPORT: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_sport
                )
            ],

            ANIMAL: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_animal
                )
            ]
        },

        fallbacks=[
            CommandHandler("cancel", cancel)
        ],

        allow_reentry=True
    )

    app.add_handler(conv_handler)

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("profile", profile))

    app.add_handler(
        MessageHandler(
            filters.Regex("^👤 Мой профиль$"),
            profile
        )
    )

    app.add_handler(
        MessageHandler(
            filters.Regex("^❓ Помощь$"),
            help_command
        )
    )

    print("Бот запущен!")

    app.run_polling()


if __name__ == "__main__":
    main()