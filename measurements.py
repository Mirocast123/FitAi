from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes
)
import database

# Состояния для ConversationHandler замеров
CHEST, WAIST, HIPS, ARM, PHOTO_FRONT, PHOTO_SIDE, PHOTO_BACK = range(7)

async def start_measurements(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начало процесса записи замеров"""
    query = update.callback_query
    if query:
        await query.answer()
        telegram_id = query.from_user.id
        message = query.message
    else:
        telegram_id = update.effective_user.id
        message = update.message

    context.user_data['telegram_id'] = telegram_id

    text = (
        "📏 Отлично! Начинаем записывать замеры.\n\n"
        "Укажи обхват груди в сантиметрах (например: 95)\n\n"
        "Измеряй на самой широкой части грудной клетки."
    )

    if query:
        await query.edit_message_text(text)
    else:
        await message.reply_text(text)

    return CHEST

async def chest_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ввода обхвата груди"""
    try:
        chest = float(update.message.text.replace(',', '.'))

        if chest < 50 or chest > 200:
            await update.message.reply_text(
                "Пожалуйста, укажи реальный обхват груди (50-200 см)"
            )
            return CHEST

        context.user_data['chest'] = chest

        await update.message.reply_text(
            "📏 Обхват талии в сантиметрах (например: 80)\n\n"
            "Измеряй в самом узком месте."
        )

        return WAIST

    except ValueError:
        await update.message.reply_text(
            "Пожалуйста, введи число (например: 95 или 95.5)"
        )
        return CHEST

async def waist_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ввода обхвата талии"""
    try:
        waist = float(update.message.text.replace(',', '.'))

        if waist < 40 or waist > 180:
            await update.message.reply_text(
                "Пожалуйста, укажи реальный обхват талии (40-180 см)"
            )
            return WAIST

        context.user_data['waist'] = waist

        await update.message.reply_text(
            "📏 Обхват бёдер в сантиметрах (например: 100)\n\n"
            "Измеряй по самой широкой части ягодиц."
        )

        return HIPS

    except ValueError:
        await update.message.reply_text(
            "Пожалуйста, введи число (например: 80 или 80.5)"
        )
        return WAIST

async def hips_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ввода обхвата бёдер"""
    try:
        hips = float(update.message.text.replace(',', '.'))

        if hips < 50 or hips > 200:
            await update.message.reply_text(
                "Пожалуйста, укажи реальный обхват бёдер (50-200 см)"
            )
            return HIPS

        context.user_data['hips'] = hips

        await update.message.reply_text(
            "📏 Обхват руки в сантиметрах (например: 30)\n\n"
            "Измеряй в самой широкой части бицепса (напряги руку)."
        )

        return ARM

    except ValueError:
        await update.message.reply_text(
            "Пожалуйста, введи число (например: 100 или 100.5)"
        )
        return HIPS

async def arm_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ввода обхвата руки"""
    try:
        arm = float(update.message.text.replace(',', '.'))

        if arm < 20 or arm > 60:
            await update.message.reply_text(
                "Пожалуйста, укажи реальный обхват руки (20-60 см)"
            )
            return ARM

        context.user_data['arm'] = arm
        telegram_id = context.user_data['telegram_id']

        # Сохраняем замеры в БД
        database.save_body_measurements(
            telegram_id=telegram_id,
            chest=context.user_data['chest'],
            waist=context.user_data['waist'],
            hips=context.user_data['hips'],
            arm=arm
        )

        # Предлагаем загрузить фото
        keyboard = [
            [InlineKeyboardButton("📸 Загрузить фото", callback_data="upload_photos")],
            [InlineKeyboardButton("⏭️ Пропустить фото", callback_data="skip_photos")]
        ]

        await update.message.reply_text(
            f"✅ Замеры сохранены!\n\n"
            f"📊 Твои замеры:\n"
            f"Грудь: {context.user_data['chest']} см\n"
            f"Талия: {context.user_data['waist']} см\n"
            f"Бёдра: {context.user_data['hips']} см\n"
            f"Рука: {arm} см\n\n"
            f"📸 Теперь давай добавим фото \"ДО\" для отслеживания прогресса!",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        return ConversationHandler.END

    except ValueError:
        await update.message.reply_text(
            "Пожалуйста, введи число (например: 30 или 30.5)"
        )
        return ARM

async def start_photo_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начало загрузки фото"""
    query = update.callback_query
    await query.answer()

    context.user_data['telegram_id'] = query.from_user.id

    # Добавляем кнопку "Пропустить фото"
    keyboard = [
        [InlineKeyboardButton("⏭️ Пропустить фото", callback_data="skip_photos")]
    ]

    await query.edit_message_text(
        "📸 Отлично!\n\n"
        "Пришли фото спереди (фас).\n\n"
        "Советы для хорошего фото:\n"
        "• Хорошее освещение\n"
        "• В полный рост\n"
        "• В облегающей одежде или купальнике\n"
        "• На однотонном фоне",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    return PHOTO_FRONT

async def photo_front_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик фото спереди"""
    if not update.message.photo:
        await update.message.reply_text("Пожалуйста, отправь фото (не файлом)")
        return PHOTO_FRONT

    photo = update.message.photo[-1]
    context.user_data['photo_front'] = photo.file_id

    telegram_id = context.user_data['telegram_id']
    database.save_progress_photo(telegram_id, photo.file_id, 'front')

    await update.message.reply_text(
        "✅ Фото спереди сохранено!\n\n"
        "📸 Теперь пришли фото сбоку (профиль)"
    )

    return PHOTO_SIDE

async def photo_side_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик фото сбоку"""
    if not update.message.photo:
        await update.message.reply_text("Пожалуйста, отправь фото (не файлом)")
        return PHOTO_SIDE

    photo = update.message.photo[-1]
    context.user_data['photo_side'] = photo.file_id

    telegram_id = context.user_data['telegram_id']
    database.save_progress_photo(telegram_id, photo.file_id, 'side')

    await update.message.reply_text(
        "✅ Фото сбоку сохранено!\n\n"
        "📸 И последнее - фото сзади"
    )

    return PHOTO_BACK

async def photo_back_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик фото сзади"""
    if not update.message.photo:
        await update.message.reply_text("Пожалуйста, отправь фото (не файлом)")
        return PHOTO_BACK

    photo = update.message.photo[-1]
    telegram_id = context.user_data['telegram_id']

    database.save_progress_photo(telegram_id, photo.file_id, 'back')

    keyboard = [
        [InlineKeyboardButton("📊 Главное меню", callback_data="main_menu")]
    ]

    await update.message.reply_text(
        "🎉 Отлично! Все фото сохранены!\n\n"
        "Теперь ты сможешь отслеживать свой прогресс и сравнивать результаты.\n\n"
        "💪 Начинай работать над своей целью, а я помогу тебе в этом!",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    context.user_data.clear()

    return ConversationHandler.END

async def skip_photos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Пропуск загрузки фото"""
    query = update.callback_query
    await query.answer()

    keyboard = [
        [InlineKeyboardButton("📊 Главное меню", callback_data="main_menu")]
    ]

    await query.edit_message_text(
        "Хорошо, фото можно добавить позже через /add_photo\n\n"
        "💪 Начинай работать над своей целью!",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    context.user_data.clear()

    return ConversationHandler.END

async def cancel_measurements(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отмена ввода замеров"""
    await update.message.reply_text(
        "Ввод замеров отменён. Можешь начать заново командой /measurements"
    )
    context.user_data.clear()
    return ConversationHandler.END

def get_measurements_handler():
    """Создание ConversationHandler для замеров"""
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(start_measurements, pattern='^add_measurements$'),
            CommandHandler('measurements', start_measurements)
        ],
        states={
            CHEST: [MessageHandler(filters.TEXT & ~filters.COMMAND, chest_handler)],
            WAIST: [MessageHandler(filters.TEXT & ~filters.COMMAND, waist_handler)],
            HIPS: [MessageHandler(filters.TEXT & ~filters.COMMAND, hips_handler)],
            ARM: [MessageHandler(filters.TEXT & ~filters.COMMAND, arm_handler)]
        },
        fallbacks=[CommandHandler('cancel', cancel_measurements)]
    )

def get_photos_handler():
    """Создание ConversationHandler для фото"""
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(start_photo_upload, pattern='^upload_photos$'),
            CommandHandler('add_photo', start_photo_upload)
        ],
        states={
            PHOTO_FRONT: [
                MessageHandler(filters.PHOTO, photo_front_handler),
                CallbackQueryHandler(skip_photos, pattern='^skip_photos$')
            ],
            PHOTO_SIDE: [MessageHandler(filters.PHOTO, photo_side_handler)],
            PHOTO_BACK: [MessageHandler(filters.PHOTO, photo_back_handler)]
        },
        fallbacks=[
            CommandHandler('cancel', cancel_measurements),
            CallbackQueryHandler(skip_photos, pattern='^skip_photos$')
        ]
    )
