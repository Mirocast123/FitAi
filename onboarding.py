from telegram import Update, LabeledPrice, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    filters,
    ContextTypes
)
from datetime import timedelta
import config
import database
import calculations
from keyboards.inline import (
    get_gender_keyboard, 
    get_goal_keyboard, 
    get_activity_keyboard,
    get_subscription_keyboard
)

# Состояния ConversationHandler
GENDER, AGE, HEIGHT, WEIGHT, GOAL, ACTIVITY = range(6)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    context.user_data['first_name'] = user.first_name
    context.user_data['telegram_id'] = user.id

    await update.message.reply_text(
        f"Привет, {user.first_name}! 👋\n\n"
        f"Я твой персональный фитнес-ассистент. Давай создадим профиль, "
        f"чтобы рассчитать твою норму калорий и макронутриентов.\n\n"
        f"Укажи свой пол:",
        reply_markup=get_gender_keyboard()
    )

    return GENDER

async def gender_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора пола"""
    query = update.callback_query
    await query.answer()

    gender = query.data.split('_')[1]
    context.user_data['gender'] = gender

    await query.edit_message_text("Сколько тебе полных лет?")

    return AGE

async def age_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ввода возраста"""
    try:
        age = int(update.message.text)
        min_age, max_age = config.VALIDATION_RANGES['age']

        if age < min_age or age > max_age:
            await update.message.reply_text(
                f"Пожалуйста, укажи возраст от {min_age} до {max_age} лет."
            )
            return AGE

        context.user_data['age'] = age

        await update.message.reply_text(
            "Укажи свой рост в сантиметрах (например: 175)"
        )

        return HEIGHT

    except ValueError:
        await update.message.reply_text(
            "Пожалуйста, введи возраст числом (например: 25)"
        )
        return AGE

async def height_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ввода роста"""
    try:
        height = int(update.message.text)
        min_height, max_height = config.VALIDATION_RANGES['height']

        if height < min_height or height > max_height:
            await update.message.reply_text(
                f"Пожалуйста, укажи рост от {min_height} до {max_height} см."
            )
            return HEIGHT

        context.user_data['height'] = height

        await update.message.reply_text(
            "Укажи свой текущий вес в килограммах (например: 70)"
        )

        return WEIGHT

    except ValueError:
        await update.message.reply_text(
            "Пожалуйста, введи рост числом (например: 180)"
        )
        return HEIGHT

async def weight_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ввода веса"""
    try:
        weight = float(update.message.text.replace(',', '.'))
        min_weight, max_weight = config.VALIDATION_RANGES['weight']

        if weight < min_weight or weight > max_weight:
            await update.message.reply_text(
                f"Пожалуйста, укажи вес от {min_weight} до {max_weight} кг."
            )
            return WEIGHT

        context.user_data['weight'] = weight

        await update.message.reply_text(
            "Выбери свою цель:",
            reply_markup=get_goal_keyboard()
        )

        return GOAL

    except ValueError:
        await update.message.reply_text(
            "Пожалуйста, введи вес числом (например: 75 или 75.5)"
        )
        return WEIGHT

async def goal_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора цели"""
    query = update.callback_query
    await query.answer()

    goal = query.data.split('_')[1]
    context.user_data['goal'] = goal

    await query.edit_message_text(
        "Какой у тебя уровень физической активности?",
        reply_markup=get_activity_keyboard()
    )

    return ACTIVITY

async def activity_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора уровня активности (финальный шаг)"""
    query = update.callback_query
    await query.answer()

    activity = query.data.split('_')[1]
    context.user_data['activity_level'] = activity

    user_data = context.user_data
    telegram_id = user_data['telegram_id']

    # Производим все расчёты
    results = calculations.calculate_all(
        gender=user_data['gender'],
        weight=user_data['weight'],
        height=user_data['height'],
        age=user_data['age'],
        activity_level=user_data['activity_level'],
        goal=user_data['goal']
    )

    # Сохраняем в базу данных
    database.save_user_profile(
        telegram_id=telegram_id,
        first_name=user_data['first_name'],
        gender=user_data['gender'],
        age=user_data['age'],
        height=user_data['height'],
        weight=user_data['weight'],
        goal=user_data['goal'],
        activity_level=user_data['activity_level'],
        bmr=results['bmr'],
        tdee=results['tdee'],
        target_calories=results['target_calories'],
        target_protein=results['protein'],
        target_fat=results['fat'],
        target_carbs=results['carbs'],
        water_intake=results['water']
    )

    # Формируем финальное сообщение
    gender_name = config.GENDER_NAMES[user_data['gender']]
    goal_name = config.GOAL_NAMES[user_data['goal']]
    activity_name = config.ACTIVITY_NAMES[user_data['activity_level']]
    water_liters = results['water'] / 1000

    profile_message = (
        f"✅ Твой профиль создан!\n\n"
        f"📊 Твои параметры:\n"
        f"Пол: {gender_name}\n"
        f"Возраст: {user_data['age']} лет\n"
        f"Рост: {user_data['height']} см\n"
        f"Вес: {user_data['weight']} кг\n"
        f"Цель: {goal_name}\n"
        f"Активность: {activity_name}\n\n"
        f"🔥 Твоя дневная норма:\n"
        f"Калории: {results['target_calories']} ккал\n\n"
        f"📦 Макронутриенты (БЖУ):\n"
        f"Белки: {results['protein']}г\n"
        f"Жиры: {results['fat']}г\n"
        f"Углеводы: {results['carbs']}г\n\n"
        f"💧 Вода:\n"
        f"{water_liters:.1f} литра ({results['water']} мл) в день"
    )

    await query.edit_message_text(profile_message)

    # Отправляем предложение подписки
    subscription_message = (
        f"🎉 Поздравляю!\n\n"
        f"Твой профиль готов, и я могу помочь тебе достичь цели.\n\n"
        f"🎁 СПЕЦИАЛЬНОЕ ПРЕДЛОЖЕНИЕ ДЛЯ НОВЫХ ПОЛЬЗОВАТЕЛЕЙ:\n\n"
        f"7 дней БЕСПЛАТНО — полный доступ ко всем функциям:\n\n"
        f"• 📊 Ежедневный трекинг калорий и БЖУ\n"
        f"• 📸 Фотоотчёты и замеры тела\n"
        f"• 🍽️ Персональный рацион питания на день\n"
        f"• 💧 Отслеживание выпитой воды\n"
        f"• ⚖️ Динамика веса с графиками\n"
        f"• 🔔 Умные напоминания\n"
        f"• 📈 Детальная аналитика прогресса\n"
        f"• 🏋️ Персональные планы тренировок\n"
        f"• 🤖 AI-помощник по питанию\n\n"
        f"Всего {config.PREMIUM_PRICE_RUB}₽/месяц после триала\n"
        f"(это всего {config.PREMIUM_PRICE_RUB // 30}₽ в день за твоё здоровье!)"
    )

    await query.message.reply_text(
        subscription_message,
        reply_markup=get_subscription_keyboard()
    )

    context.user_data.clear()

    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отмена процесса онбординга"""
    await update.message.reply_text(
        "Процесс создания профиля отменён. "
        "Используй /start чтобы начать заново."
    )
    context.user_data.clear()
    return ConversationHandler.END

# Обработчики подписки (вне ConversationHandler)
async def handle_trial_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Активация пробного периода"""
    query = update.callback_query
    await query.answer()

    telegram_id = query.from_user.id

    # Активируем триал
    end_date = database.activate_trial(telegram_id)

    # ПЛАНИРУЕМ НАПОМИНАНИЯ
    from handlers.reminders import send_day3_reminder, send_day5_reminder, send_day7_reminder

    # День 3 - мягкое напоминание (через 3 дня)
    context.job_queue.run_once(
        send_day3_reminder,
        when=timedelta(days=3),
        data={'telegram_id': telegram_id},
        name=f'day3_reminder_{telegram_id}'
    )

    # День 5 - напоминание с акцентом (через 5 дней)
    context.job_queue.run_once(
        send_day5_reminder,
        when=timedelta(days=5),
        data={'telegram_id': telegram_id},
        name=f'day5_reminder_{telegram_id}'
    )

    # День 7 - последний день (через 7 дней)
    context.job_queue.run_once(
        send_day7_reminder,
        when=timedelta(days=7),
        data={'telegram_id': telegram_id},
        name=f'day7_reminder_{telegram_id}'
    )

    # Отправляем сообщение об активации с предложением замеров
    keyboard = [
        [InlineKeyboardButton("📏 Записать замеры", callback_data="add_measurements")],
        [InlineKeyboardButton("⏭️ Пропустить замеры", callback_data="skip_to_photos")]
    ]

    await query.edit_message_text(
        f"🎉 Поздравляю!\n\n"
        f"✅ Твой пробный период активирован!\n\n"
        f"Тебе доступны все премиум функции до {end_date.strftime('%d.%m.%Y %H:%M')}\n\n"
        f"📸 Давай начнём с важного шага!\n\n"
        f"Для эффективного отслеживания прогресса рекомендую:\n\n"
        f"1️⃣ Сделать фото \"ДО\" (спереди, сбоку, сзади)\n"
        f"2️⃣ Записать замеры тела:\n"
        f"   • Обхват груди\n"
        f"   • Обхват талии\n"
        f"   • Обхват бёдер\n"
        f"   • Обхват руки\n\n"
        f"Это поможет увидеть реальный прогресс, даже если вес не меняется! 💪",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_premium_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка покупки премиум подписки через Telegram Stars"""
    query = update.callback_query
    await query.answer()

    telegram_id = query.from_user.id

    # Отменяем все запланированные напоминания для этого пользователя
    current_jobs = context.job_queue.get_jobs_by_name(f'day3_reminder_{telegram_id}')
    for job in current_jobs:
        job.schedule_removal()

    current_jobs = context.job_queue.get_jobs_by_name(f'day5_reminder_{telegram_id}')
    for job in current_jobs:
        job.schedule_removal()

    current_jobs = context.job_queue.get_jobs_by_name(f'day7_reminder_{telegram_id}')
    for job in current_jobs:
        job.schedule_removal()

    # Создаём инвойс для оплаты через Telegram Stars
    title = "FitTracker Premium подписка"
    description = (
        f"Премиум подписка на 1 месяц\n\n"
        f"✅ Все функции бота\n"
        f"✅ Без ограничений\n"
        f"✅ Поддержка 24/7"
    )

    # Цена в Telegram Stars
    prices = [LabeledPrice(label="Premium подписка (1 месяц)", amount=config.PREMIUM_PRICE_STARS)]

    await context.bot.send_invoice(
        chat_id=query.message.chat_id,
        title=title,
        description=description,
        payload=f"premium_sub_{telegram_id}",
        provider_token="",  # Для Telegram Stars оставляем пустым
        currency="XTR",  # XTR = Telegram Stars
        prices=prices,
        start_parameter="premium-subscription"
    )

    await query.edit_message_text(
        "⭐ Счёт на оплату отправлен!\n\n"
        "Оплати через Telegram Stars, и подписка активируется автоматически."
    )

async def successful_payment_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка успешной оплаты"""
    telegram_id = update.message.from_user.id

    # Отменяем все напоминания
    current_jobs = context.job_queue.get_jobs_by_name(f'day3_reminder_{telegram_id}')
    for job in current_jobs:
        job.schedule_removal()

    current_jobs = context.job_queue.get_jobs_by_name(f'day5_reminder_{telegram_id}')
    for job in current_jobs:
        job.schedule_removal()

    current_jobs = context.job_queue.get_jobs_by_name(f'day7_reminder_{telegram_id}')
    for job in current_jobs:
        job.schedule_removal()

    # Активируем премиум подписку
    end_date = database.activate_premium(telegram_id, months=1)

    # Предлагаем записать замеры
    keyboard = [
        [InlineKeyboardButton("📏 Записать замеры", callback_data="add_measurements")],
        [InlineKeyboardButton("⏭️ Пропустить замеры", callback_data="skip_to_photos")]
    ]

    await update.message.reply_text(
        f"🎉 Спасибо за покупку!\n\n"
        f"✅ Премиум подписка активирована до {end_date.strftime('%d.%m.%Y %H:%M')}\n\n"
        f"📸 Давай начнём с важного шага!\n\n"
        f"Для эффективного отслеживания прогресса рекомендую:\n\n"
        f"1️⃣ Сделать фото \"ДО\" (спереди, сбоку, сзади)\n"
        f"2️⃣ Записать замеры тела:\n"
        f"   • Обхват груди\n"
        f"   • Обхват талии\n"
        f"   • Обхват бёдер\n"
        f"   • Обхват руки\n\n"
        f"Это поможет увидеть реальный прогресс! 💪",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def skip_to_photos_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик пропуска замеров - переход сразу к фото"""
    query = update.callback_query
    await query.answer()

    telegram_id = query.from_user.id
    context.user_data['telegram_id'] = telegram_id

    await query.edit_message_text(
        "📸 Отлично!\n\n"
        "Пришли фото спереди (фас).\n\n"
        "Советы для хорошего фото:\n"
        "• Хорошее освещение\n"
        "• В полный рост\n"
        "• В облегающей одежде или купальнике\n"
        "• На однотонном фоне"
    )

async def skip_measurements_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик полного пропуска (и замеров и фото)"""
    query = update.callback_query
    await query.answer()

    keyboard = [
        [InlineKeyboardButton("📊 Главное меню", callback_data="main_menu")]
    ]

    await query.edit_message_text(
        "Хорошо, замеры и фото можно добавить позже:\n"
        "/measurements - добавить замеры\n"
        "/add_photo - загрузить фото\n\n"
        "💪 Начинай работать над своей целью!",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

def get_onboarding_handler():
    """Создание ConversationHandler для онбординга"""
    return ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            GENDER: [CallbackQueryHandler(gender_handler, pattern='^gender_')],
            AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, age_handler)],
            HEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, height_handler)],
            WEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, weight_handler)],
            GOAL: [CallbackQueryHandler(goal_handler, pattern='^goal_')],
            ACTIVITY: [CallbackQueryHandler(activity_handler, pattern='^activity_')]
        },
        fallbacks=[CommandHandler('cancel', cancel)],
        per_message=False
    )
