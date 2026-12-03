import logging
from datetime import datetime
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)


def log_payment(user_info: str, payment_details: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open("payments.txt", "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {user_info} | {payment_details}\n")
    except Exception as e:
        logging.error(f"Error writing to log file: {e}")


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    text = f"أهلاً بك {user.first_name} في بوت الخدمات. يرجى اختيار الخدمة المطلوبة:"
    keyboard = [
        [InlineKeyboardButton("شحن رصيد", callback_data="deposit_menu")],
        [InlineKeyboardButton("المساعدة", callback_data="help")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.message:
        await update.message.reply_text(text, reply_markup=reply_markup)
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=reply_markup)


async def deposit_menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    text = "اختر وسيلة الشحن المناسبة:"
    keyboard = [
        [InlineKeyboardButton("شام كاش", callback_data="deposit_shamcash")],
        [InlineKeyboardButton("سيرياتيل كاش", callback_data="deposit_syriatel")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(text, reply_markup=reply_markup)

async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    user_data = f"ID: {query.from_user.id} - Name: {query.from_user.first_name}"

    if query.data == "deposit_shamcash":
        
        photo_url = "https://ibb.co/DHkd7V7g"
        text = (
            "يرجى تحويل المبلغ إلى الرقم المعتمد أدناه، وإرسال رقم العملية للتأكيد.\n\n"
            "رقم شام كاش: https://ibb.co/DHkd7V7g"
        )
        await context.bot.send_photo(chat_id=query.message.chat_id, photo=photo_url)
        await query.edit_message_text(text)
        log_payment(user_data, "طلب بيانات شحن شام كاش")

    elif query.data == "deposit_syriatel":
        text = (
            "يرجى تحويل المبلغ إلى الرقم المعتمد أدناه، وإرسال رقم العملية للتأكيد.\n\n"
            "رقم سيرياتيل كاش: 21034737"
        )
        await query.edit_message_text(text)
        log_payment(user_data, "طلب بيانات شحن سيرياتيل كاش")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text
    user = update.effective_user
    user_info = f"ID: {user.id} - Name: {user.first_name}"

    log_payment(user_info, f"رسالة مستلمة: {text}")
    await update.message.reply_text("تم استلام رسالتك، جاري التحقق من الدفعة يدوياً.")


def main() -> None:
    bot_token = "9204679103:AAFetAxbk0w-XJSo4qeR1en7XFhPJJ-dXLU"
    app = ApplicationBuilder().token(bot_token).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CallbackQueryHandler(deposit_menu_handler, pattern="^deposit_menu$"))
    app.add_handler(CallbackQueryHandler(handle_callback_query, pattern="^deposit_(shamcash|syriatel)$"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
