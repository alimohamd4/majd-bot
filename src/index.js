function logPayment(userInfo, paymentDetails) {
  const timestamp = new Date().toISOString().replace("T", " ").substring(0, 19) + " UTC";
  console.log(`[${timestamp}] ${userInfo} | ${paymentDetails}`);
}

async function tgApi(token, method, data) {
  const url = `https://api.telegram.org/bot${token}/${method}`;
  return await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export default {
  async fetch(request, env) {
    if (request.method !== "POST") {
      return new Response("Bot is active!", { status: 200 });
    }

    const token = env.BOT_TOKEN;

    try {
      const update = await request.json();

      // 1. التعامل مع الرسائل النصية والأوامر
      if (update.message && update.message.text) {
        const message = update.message;
        const chatId = message.chat.id;
        const text = message.text;
        const user = message.from || {};
        const firstName = user.first_name || "مستخدم";
        const userId = user.id || "Unknown";

        if (text === "/start") {
          const replyText = `أهلاً بك ${firstName} في بوت الخدمات. يرجى اختيار الخدمة المطلوبة:`;
          const keyboard = {
            inline_keyboard: [
              [{ text: "شحن رصيد", callback_data: "deposit_menu" }],
              [{ text: "المساعدة", callback_data: "help" }],
            ],
          };
          await tgApi(token, "sendMessage", {
            chat_id: chatId,
            text: replyText,
            reply_markup: keyboard,
          });
        } else if (!text.startsWith("/")) {
          const userInfo = `ID: ${userId} - Name: ${firstName}`;
          logPayment(userInfo, `رسالة مستلمة: ${text}`);
          await tgApi(token, "sendMessage", {
            chat_id: chatId,
            text: "تم استلام رسالتك، جاري التحقق من الدفعة يدوياً.",
          });
        }
      }

      // 2. التعامل مع ضغطات الأزرار (CallbackQuery)
      else if (update.callback_query) {
        const query = update.callback_query;
        const queryId = query.id;
        const data = query.data || "";
        const chatId = query.message.chat.id;
        const messageId = query.message.message_id;
        const user = query.from || {};
        const firstName = user.first_name || "مستخدم";
        const userId = user.id || "Unknown";
        const userData = `ID: ${userId} - Name: ${firstName}`;

        await tgApi(token, "answerCallbackQuery", { callback_query_id: queryId });

        if (data === "deposit_menu") {
          const text = "اختر وسيلة الشحن المناسبة:";
          const keyboard = {
            inline_keyboard: [
              [{ text: "شام كاش", callback_data: "deposit_shamcash" }],
              [{ text: "سيرياتيل كاش", callback_data: "deposit_syriatel" }],
            ],
          };
          await tgApi(token, "editMessageText", {
            chat_id: chatId,
            message_id: messageId,
            text: text,
            reply_markup: keyboard,
          });
        } else if (data === "deposit_shamcash") {
          const photoUrl = "https://ibb.co/DHkd7V7g";
          const text =
            "يرجى تحويل المبلغ إلى الرقم المعتمد أدناه، وإرسال رقم العملية للتأكيد.\n\n" +
            "رقم شام كاش: https://ibb.co/DHkd7V7g";
          await tgApi(token, "sendPhoto", {
            chat_id: chatId,
            photo: photoUrl,
          });
          await tgApi(token, "editMessageText", {
            chat_id: chatId,
            message_id: messageId,
            text: text,
          });
          logPayment(userData, "طلب بيانات شحن شام كاش");
        } else if (data === "deposit_syriatel") {
          const text =
            "يرجى تحويل المبلغ إلى الرقم المعتمد أدناه، وإرسال رقم العملية للتأكيد.\n\n" +
            "رقم سيرياتيل كاش: 21034737";
          await tgApi(token, "editMessageText", {
            chat_id: chatId,
            message_id: messageId,
            text: text,
          });
          logPayment(userData, "طلب بيانات شحن سيرياتيل كاش");
        } else if (data === "help") {
          await tgApi(token, "editMessageText", {
            chat_id: chatId,
            message_id: messageId,
            text: "للمساعدة أو الاستفسار، يرجى إرسال رسالتك مباشرة هنا وسنقوم بالرد عليك.",
          });
        }
      }
    } catch (e) {
      console.error("Error processing update:", e);
    }

    return new Response("OK", { status: 200 });
  },
};
