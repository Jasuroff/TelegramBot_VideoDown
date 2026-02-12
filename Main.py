import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
from deep_translator import GoogleTranslator

# Logging sozlamalari
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Bot tokeni (https://t.me/BotFather dan oling)
TOKEN = "8220748846:AAG3_ISv77aHap-qyuUZccMlCLG4CsKxGKc"

# Foydalanuvchi vaqtinchalik xabarlarini saqlash
user_texts = {}

# Mavjud tillar (bayroqlar bilan)
LANGUAGES_WITH_FLAGS = {
    'uz': '🇺🇿 O\'zbekcha',
    'en': '🇬🇧 Inglizcha',
    'ru': '🇷🇺 Ruscha',
    'ar': '🇸🇦 Arabcha',
    'tr': '🇹🇷 Turkcha',
    'de': '🇩🇪 Nemischa',
    'fr': '🇫🇷 Fransuzcha',
    'es': '🇪🇸 Ispancha',
    'it': '🇮🇹 Italyancha',
    'pt': '🇵🇹 Portugalcha',
    'nl': '🇳🇱 Gollandcha',
    'pl': '🇵🇱 Polyakcha',
    'ja': '🇯🇵 Yaponcha',
    'ko': '🇰🇷 Koreyscha',
    'zh-cn': '🇨🇳 Xitoycha',
    'hi': '🇮🇳 Hindcha',
    'id': '🇮🇩 Indonezcha',
    'ms': '🇲🇾 Malaycha',
    'fa': '🇮🇷 Forscha',
    'ur': '🇵🇷 Urducha',
    'sw': '🇰🇪 Suaxilicha',
    'vi': '🇻🇳 Vyetnamcha',
    'th': '🇹🇭 Taycha',
    'el': '🇬🇷 Yunoncha',
    'he': '🇮🇱 Ibroniycha',
    'la': '🏛️ Lotincha',
    'cy': '🏴 Welshcha',
    'ga': '🇮🇪 Irlandcha',
    'is': '🇮🇸 Islandcha',
    'no': '🇳🇴 Norvegcha',
    'sv': '🇸🇪 Shvedcha',
    'fi': '🇫🇮 Fincha',
    'da': '🇩🇰 Dancha',
    'cs': '🇨🇿 Chexcha',
    'sk': '🇸🇰 Slovakcha',
    'hu': '🇭🇺 Vengrcha',
    'ro': '🇷🇴 Rumincha',
    'bg': '🇧🇬 Bolgarcha',
    'sr': '🇷🇸 Serbcha',
    'hr': '🇭🇷 Xorvatcha',
    'sq': '🇦🇱 Albancha',
    'mk': '🇲🇰 Makedoncha',
    'lt': '🇱🇹 Litvacha',
    'lv': '🇱🇻 Latishcha',
    'et': '🇪🇪 Estoncha',
    'uk': '🇺🇦 Ukraincha',
    'be': '🇧🇾 Beloruscha',
    'ka': '🇬🇪 Gruzincha',
    'hy': '🇦🇲 Armancha',
    'az': '🇦🇿 Ozarbayjoncha',
    'kk': '🇰🇿 Qozoqcha',
    'ky': '🇰🇬 Qirgizcha',
    'tg': '🇹🇯 Tojikcha',
'tk': '🇹🇲 Turkmancha',
'mn': '🇲🇳 Mongulcha',
'ne': '🇳🇵 Nepolcha',
'si': '🇱🇰 Singalcha',
'am': '🇪🇹 Amxarcha',
'my': '🇲🇲 Birmancha',
'km': '🇰🇭 Kxmercha',
'lo': '🇱🇦 Laoscha',
'ta': '🇮🇳 Tamilcha',
'te': '🇮🇳 Telugucha',
'ml': '🇮🇳 Malayalamcha',
'kn': '🇮🇳 Kannadacha',
'mr': '🇮🇳 Maratxicha',
'gu': '🇮🇳 Gujaratcha',
'pa': '🇮🇳 Panjobcha',
'bn': '🇧🇩 Bengalcha',
'tl': '🇵🇭 Tagalcha',
'jv': '🇮🇩 Yavancha',
'su': '🇮🇩 Sundancha',
'ceb': '🇵🇭 Sebuancha',
'mg': '🇲🇬 Malagasicha',
'ny': '🇲🇼 Chewacha',
'sn': '🇿🇼 Shonacha',
'st': '🇱🇸 Sesotocha',
'tn': '🇧🇦 Tsvanscha',
'xh': '🇿🇦 Kosacha',
'zu': '🇿🇦 Zulucha',
'yo': '🇳🇬 Yorubacha',
'ig': '🇳🇬 Igbocha',
'ha': '🇳🇬 Hausacha',
'so': '🇸🇴 Somalicha',
'am': '🇪🇹 Amxarcha',
'ti': '🇪🇷 Tigraycha',
'rw': '🇷🇼 Kinyarwandacha',
'rn': '🇧🇮 Kirundicha',
'lg': '🇺🇦 Lugandacha',
'ln': '🇨🇩 Lingalacha',
'ny': '🇲🇼 Chewacha',
}

# /start komandasi
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    welcome_text = (
        f"🌐 **Assalomu alaykum, {user.first_name}!**\n\n"
        f"✅ Men **tarjimon bot**man.\n\n"
        f"📝 **Qanday ishlaydi:**\n"
        f"1️⃣ Menga istalgan matn yuboring\n"
        f"2️⃣ Qaysi tilga tarjima qilishni tanlang\n"
        f"3️⃣ Men matningizni tanlangan tilga o'giraman\n\n"
        f"⚡️ **Tezkor tarjima:**\n"
        f"Dastur orqali to'g'ridan-to'g'ri tilni tanlang!\n\n"
        f"🎯 **Hoziroq matn yuboring!**"
    )
    await update.message.reply_text(welcome_text, parse_mode='Markdown')


# Matn qabul qilish - til tanlash menyusini ko'rsatish
async def receive_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    # Foydalanuvchi matnini saqlash
    user_texts[user_id] = text

    # Til tanlash tugmalarini yaratish (4 ustun, bayroqlar bilan)
    keyboard = []
    row = []
    count = 0

    # Eng ko'p ishlatiladigan tillarni birinchi qatorga joylashtirish
    popular_langs = ['uz', 'en', 'ru', 'tr']
    for code in popular_langs:
        if code in LANGUAGES_WITH_FLAGS:
            button = InlineKeyboardButton(
                LANGUAGES_WITH_FLAGS[code],
                callback_data=f'translate_{code}'
            )
            row.append(button)
            count += 1
    keyboard.append(row)

    # Qolgan tillarni 4 ustunda joylashtirish
    row = []
    for code, name in LANGUAGES_WITH_FLAGS.items():
        if code not in popular_langs:  # Popular tillarni o'tkazib yuborish
            button = InlineKeyboardButton(name, callback_data=f'translate_{code}')
            row.append(button)
            count += 1

            if count % 4 == 0:  # 4 tadan keyin yangi qator
                keyboard.append(row)
                row = []

    # Qolgan tugmalarni qo'shish
    if row:
        keyboard.append(row)

    # Qo'shimcha tugmalar
    keyboard.append([
        InlineKeyboardButton("🔍 Avtomatik aniqlash", callback_data='translate_auto'),
        InlineKeyboardButton("❌ Bekor qilish", callback_data='cancel')
    ])

    reply_markup = InlineKeyboardMarkup(keyboard)

    # Matn qisqartmasi (agar uzun bo'lsa)
    preview_text = text[:50] + "..." if len(text) > 50 else text

    await update.message.reply_text(
        f"📝 **Sizning matningiz:**\n\"{preview_text}\"\n\n"
        f"🌍 **Qaysi tilga tarjima qilay?**\n\n"
        f"Quyidagi tillardan birini tanlang:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


# Tarjima qilish funksiyasi
async def translate_and_send(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id, text, target_lang):
    try:
        if target_lang == 'auto':
            # Avtomatik aniqlash - ingliz tiliga tarjima
            translated = GoogleTranslator(source='auto', target='en').translate(text)
            target_name = "Ingliz tili (avtomatik)"
        else:
            translated = GoogleTranslator(source='auto', target=target_lang).translate(text)
            target_name = LANGUAGES_WITH_FLAGS.get(target_lang, target_lang)

        # Asl matn qisqartmasi
        original_preview = text[:200] + "..." if len(text) > 200 else text
        translated_preview = translated[:200] + "..." if len(translated) > 200 else translated

        response = (
            f"✅ **Tarjima tugallandi!**\n\n"
            f"📝 **Asl matn:**\n{original_preview}\n\n"
            f"🔄 **Tarjima ({target_name}):**\n{translated_preview}\n\n"
            f"📊 **Matn uzunligi:** {len(text)} ta belgi\n"
            f"⚡️ **Holat:** Muvaffaqiyatli"
        )

        # Javobni tahrirlash yoki yangi xabar yuborish
        if update.callback_query:
            await update.callback_query.edit_message_text(response, parse_mode='Markdown')
        else:
            await update.message.reply_text(response, parse_mode='Markdown')

        # Yana tarjima qilish uchun tugmalar
        keyboard = [
            [InlineKeyboardButton("🔄 Yangi tarjima", callback_data='new_translation')],
            [InlineKeyboardButton("❌ Yopish", callback_data='close')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await context.bot.send_message(
            chat_id=user_id,
            text="Yana tarjima qilishni xohlaysizmi?",
            reply_markup=reply_markup
        )

    except Exception as e:
        error_text = f"❌ Xatolik yuz berdi: {str(e)}\n\nIltimos, qayta urinib ko'ring."
        if update.callback_query:
            await update.callback_query.edit_message_text(error_text)
        else:
            await update.message.reply_text(error_text)


# Inline tugmalar bosilganda
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    data = query.data

    if data == 'close':
        await query.delete_message()
        await query.message.reply_text("✅ Bot yopildi. Yana /start bosing!")

    elif data == 'cancel':
        await query.edit_message_text("❌ Tarjima bekor qilindi. Yangi matn yuboring!")
        if user_id in user_texts:
            del user_texts[user_id]

    elif data == 'new_translation':
        await query.delete_message()
        await query.message.reply_text(
            "📝 Yangi matn yuboring!\n"
            "Men uni istalgan tilga tarjima qilib beraman."
        )

    elif data.startswith('translate_'):
        target_lang = data.replace('translate_', '')

        if user_id in user_texts:
            text = user_texts[user_id]
            await translate_and_send(update, context, user_id, text, target_lang)
            # Tarjimadan keyin matnni o'chirish
            del user_texts[user_id]
        else:
            await query.edit_message_text(
                "❌ Matn topilmadi. Iltimos, qaytadan matn yuboring!"
            )


# /help komandasi
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "📚 **Yordam**\n\n"
        "🔹 **Asosiy funksiya:**\n"
        "• Istalgan matn yuboring\n"
        "• 50+ til bayroqlar bilan\n"
        "• Bir zumda tarjima\n\n"
        "🔹 **Mavjud tillar:**\n"
    )

    # Tillarni bayroqlar bilan ko'rsatish
    lang_list = []
    for code, name in list(LANGUAGES_WITH_FLAGS.items())[:20]:  # 20 ta til
        lang_list.append(f"• {name}")

    help_text += "\n".join(lang_list) + "\n\n"
    help_text += "🎯 **Hoziroq matn yuborib ko'ring!**"

    await update.message.reply_text(help_text, parse_mode='Markdown')


# Xatoliklarni qayta ishlash
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print(f"Xatolik yuz berdi: {context.error}")
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ Texnik xatolik yuz berdi. Iltimos, qayta urinib ko'ring."
        )


# Asosiy funksiya
def main():
    # Botni yaratish
    application = Application.builder().token(TOKEN).build()

    # Handlerlarni qo'shish
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("yordam", help_command))

    # Inline tugmalar uchun handler
    application.add_handler(CallbackQueryHandler(button_handler))

    # Matnli xabarlar uchun handler (COMMAND emas)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_text))

    # Xatolik handleri
    application.add_error_handler(error_handler)

    # Botni ishga tushirish
    print("🌐 Tarjimon bot ishga tushdi...")
    print("📊 50+ til, bayroqlar bilan!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()