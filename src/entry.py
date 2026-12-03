import json
from datetime import datetime
from workers import WorkerEntrypoint, Response
from js import fetch, Object
from pyodide.ffi import to_js


def log_payment(user_info: str, payment_details: str) -> None:
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"[{timestamp}] {user_info} | {payment_details}")


async def tg_api(token: str, method: str, data: dict):
    url = f"https://api.telegram.org/bot{token}/{method}"
    options = to_js(
        {
            "method": "POST",
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(data),
        },
        dict_converter=Object.fromEntries,
    )
    return await fetch(url, options)


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        if request.method != "POST":
            return Response("Bot is active!", status=200)

        token = self.env.BOT_TOKEN

        try:
            body_text = await request.text()
            update = json.loads(body_text)

            # 1. التعامل مع الرسائل النصية والأوامر
            if "message" in update and "text" in update["message"]:
                message = update["message"]
                chat_id = message["chat"]["id"]
                text = message["text"]
                user = message.get("from", {})
                first_name = user.get("first_name", "مستخدم")
                user_id = user.get("id", "Unknown")

                if text == "/start":
                    reply_text = f"أهلاً بك {first_name} في بوت الخدمات. يرجى اختيار الخدمة المطلوبة:"
                    keyboard = {
                        "inline_keyboard": [
                            [{"text": "شحن رصيد", "callback_data": "deposit_menu"}],
                            [{"text": "المساعدة", "callback_data": "help"}],
                        ]
                    }
                    await tg_api(
                        token,
                        "sendMessage",
                        {
                            "chat_id": chat_id,
                            "text": reply_text,
                            "reply_markup": keyboard,
                        },
                    )

                elif not text.startswith("/"):
                    user_info = f"ID: {user_id} - Name: {first_name}"
                    log_payment(user_info, f"رسالة مستلمة: {text}")
                    await tg_api(
                        token,
                        "sendMessage",
                        {
                            "chat_id": chat_id,
                            "text": "تم استلام رسالتك، جاري التحقق من الدفعة يدوياً.",
                        },
                    )

            # 2. التعامل مع ضغطات الأزرار (CallbackQuery)
            elif "callback_query" in update:
                query = update["callback_query"]
                query_id = query["id"]
                data = query.get("data", "")
                chat_id = query["message"]["chat"]["id"]
                message_id = query["message"]["message_id"]
                user = query.get("from", {})
                first_name = user.get("first_name", "مستخدم")
                user_id = user.get("id", "Unknown")
                user_data = f"ID: {user_id} - Name: {first_name}"

                await tg_api(token, "answerCallbackQuery", {"callback_query_id": query_id})

                if data == "deposit_menu":
                    text = "اختر وسيلة الشحن المناسبة:"
                    keyboard = {
                        "inline_keyboard": [
                            [{"text": "شام كاش", "callback_data": "deposit_shamcash"}],
                            [{"text": "سيرياتيل كاش", "callback_data": "deposit_syriatel"}],
                        ]
                    }
                    await tg_api(
                        token,
                        "editMessageText",
                        {
                            "chat_id": chat_id,
                            "message_id": message_id,
                            "text": text,
                            "reply_markup": keyboard,
                        },
                    )

                elif data == "deposit_shamcash":
                    photo_url = "https://ibb.co/DHkd7V7g"
                    text = (
                        "يرجى تحويل المبلغ إلى الرقم المعتمد أدناه، وإرسال رقم العملية للتأكيد.\n\n"
                        "رقم شام كاش: https://ibb.co/DHkd7V7g"
                    )
                    await tg_api(
                        token,
                        "sendPhoto",
                        {"chat_id": chat_id, "photo": photo_url},
                    )
                    await tg_api(
                        token,
                        "editMessageText",
                        {
                            "chat_id": chat_id,
                            "message_id": message_id,
                            "text": text,
                        },
                    )
                    log_payment(user_data, "طلب بيانات شحن شام كاش")

                elif data == "deposit_syriatel":
                    text = (
                        "يرجى تحويل المبلغ إلى الرقم المعتمد أدناه، وإرسال رقم العملية للتأكيد.\n\n"
                        "رقم سيرياتيل كاش: 21034737"
                    )
                    await tg_api(
                        token,
                        "editMessageText",
                        {
                            "chat_id": chat_id,
                            "message_id": message_id,
                            "text": text,
                        },
                    )
                    log_payment(user_data, "طلب بيانات شحن سيرياتيل كاش")

                elif data == "help":
                    await tg_api(
                        token,
                        "editMessageText",
                        {
                            "chat_id": chat_id,
                            "message_id": message_id,
                            "text": "للمساعدة أو الاستفسار، يرجى إرسال رسالتك مباشرة هنا وسنقوم بالرد عليك.",
                        },
                    )

        except Exception as e:
            print("Error processing update:", str(e))

        return Response("OK", status=200)
