from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from config import BOT_TOKEN
from database import init_db, save_dream
from dream_analysis import analyze_dream, QUESTIONS

# Хранилище состояний пользователей
user_states = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start. Запускает сессию толкования."""
    await update.message.reply_text(
        "Привет! Я Экзаменатор снов. Опишите, что вам приснилось, и я помогу разобраться в значении сна✨\n\n"
        "Просто напишите свой сон в свободной форме🖌️"
    )
    user_states[update.effective_user.id] = {"step": 0, "dream_text": "", "answers": []}

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает все текстовые сообщения, кроме команд."""
    user_id = update.effective_user.id
    text = update.message.text

    if user_id not in user_states:
        await start(update, context)
        return

    state = user_states[user_id]

    if state["step"] == 0:
        # Сохраняем описание сна
        state["dream_text"] = text
        state["step"] = 1
        # Задаём первый вопрос
        await update.message.reply_text(f"Вопрос 1: {QUESTIONS[0]}")
    elif state["step"] <= len(QUESTIONS):
        # Сохраняем ответ на предыдущий вопрос
        state["answers"].append(text)
        # Если ещё есть вопросы — задаём следующий
        if state["step"] < len(QUESTIONS):
            await update.message.reply_text(f"Вопрос {state['step']+1}: {QUESTIONS[state['step']]}")
            state["step"] += 1
        else:
            # Все вопросы отвечены — анализируем
            await update.message.reply_text("Спасибо! Анализирую ваш сон...")
            interpretation = analyze_dream(state["dream_text"], state["answers"])
            await update.message.reply_text(f"Результат интерпретации:\n\n{interpretation}")

            # Сохраняем в БД
            save_dream(user_id, state["dream_text"], state["answers"], interpretation)

            # Сбрасываем состояние
            await update.message.reply_text("Если хотите проанализировать ещё один сон, просто опишите его.")
            user_states[user_id] = {"step": 0, "dream_text": "", "answers": []}
    else:
        await start(update, context)

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /cancel — прерывает диалог."""
    user_id = update.effective_user.id
    if user_id in user_states:
        del user_states[user_id]
    await update.message.reply_text("Диалог прерван. Чтобы начать заново, просто опишите сон.")

def main():
    init_db()
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()