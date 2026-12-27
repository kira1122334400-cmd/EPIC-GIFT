import random
import os
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")

players = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id

    players[user] = {
        "balance": 1000,
        "target": 1.50
    }

    await update.message.reply_text(
        "🚀 EPIC GIFT BOT\n\n"
        "💰 Баланс: 1000 виртуальных монет\n"
        "🎯 Автовыход: 1.50x\n\n"
        "/play — запустить игру\n"
        "/target 1.50 — изменить коэффициент\n"
        "/balance — проверить баланс"
    )

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id
    player = players.setdefault(
        user, {"balance": 1000, "target": 1.50}
    )

    await update.message.reply_text(
        f"💰 Баланс: {player['balance']} монет"
    )

async def target(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id

    try:
        value = float(context.args[0])

        if not 1.01 <= value <= 100:
            raise ValueError

        player = players.setdefault(
            user, {"balance": 1000, "target": 1.50}
        )
        player["target"] = value

        await update.message.reply_text(
            f"🎯 Автовыход установлен: {value:.2f}x"
        )

    except (ValueError, IndexError):
        await update.message.reply_text(
            "Используй: /target 1.50"
        )

async def play(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id

    player = players.setdefault(
        user, {"balance": 1000, "target": 1.50}
    )

    if player["balance"] < 100:
        await update.message.reply_text("Недостаточно монет!")
        return

    bet = 100
    player["balance"] -= bet

    crash = random.uniform(1.01, 5.00)
    target_value = player["target"]

    if crash >= target_value:
        win = int(bet * target_value)
        player["balance"] += win

        result = (
            f"🚀 Ракета достигла {target_value:.2f}x!\n"
            f"🤖 Автовыход сработал!\n"
            f"💰 Выигрыш: {win} монет"
        )
    else:
        result = (
            f"💥 Ракета остановилась на {crash:.2f}x\n"
            f"Автовыход {target_value:.2f}x "
            f"не успел сработать."
        )

    await update.message.reply_text(
        result + f"\n\n💳 Баланс: {player['balance']}"
    )

def main():
    if not TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("balance", balance))
    app.add_handler(CommandHandler("target", target))
    app.add_handler(CommandHandler("play", play))

    app.run_polling()

if __name__ == "__main__":
    main()
