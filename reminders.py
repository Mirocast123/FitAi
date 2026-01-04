from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from datetime import datetime
import database

async def send_day3_reminder(context: ContextTypes.DEFAULT_TYPE):
    """Напоминание на 3-й день триала"""
    job = context.job
    telegram_id = job.data['telegram_id']

    message = (
        "💡 Полезный совет!\n\n"
        "Ты уже 3 дня пользуешься ботом! 🎉\n\n"
        "Осталось 4 дня пробного периода.\n\n"
        "Чтобы не потерять свой прогресс и все данные после окончания триала, "
        "оформи подписку заранее:\n\n"
        "💎 Всего 449₽/месяц (15₽ в день)"
    )

    keyboard = [
        [InlineKeyboardButton("💰 Оформить подписку", callback_data="sub_premium")],
        [InlineKeyboardButton("📊 Посмотреть мой прогресс", callback_data="show_stats")]
    ]

    await context.bot.send_message(
        chat_id=telegram_id,
        text=message,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def send_day5_reminder(context: ContextTypes.DEFAULT_TYPE):
    """Напоминание на 5-й день триала"""
    job = context.job
    telegram_id = job.data['telegram_id']

    message = (
        "⚡️ Внимание!\n\n"
        "Через 2 дня заканчивается пробный период.\n\n"
        "За это время ты отлично поработал! 💪\n\n"
        "Не потеряй свой прогресс! Оформи подписку и продолжай двигаться к цели 🎯\n\n"
        "💎 449₽/месяц"
    )

    keyboard = [
        [InlineKeyboardButton("💰 Оформить подписку", callback_data="sub_premium")],
        [InlineKeyboardButton("⏰ Напомнить позже", callback_data="remind_later")]
    ]

    await context.bot.send_message(
        chat_id=telegram_id,
        text=message,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def send_day7_reminder(context: ContextTypes.DEFAULT_TYPE):
    """Напоминание на 7-й день триала (последний день)"""
    job = context.job
    telegram_id = job.data['telegram_id']

    message = (
        "🔥 Последний день триала!\n\n"
        "Завтра доступ к боту будет ограничен.\n\n"
        "Ты проделал отличную работу за эту неделю! 🌟\n\n"
        "Не останавливайся на полпути! Продолжи свой путь к идеальной форме.\n\n"
        "💎 Подписка: 449₽/месяц\n"
        "🎁 Специальное предложение: оформи сейчас и продолжай без перерывов!"
    )

    keyboard = [
        [InlineKeyboardButton("💰 Оформить подписку", callback_data="sub_premium")],
        [InlineKeyboardButton("❌ Нет, спасибо", callback_data="decline_sub")]
    ]

    await context.bot.send_message(
        chat_id=telegram_id,
        text=message,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def send_expired_reminder(context: ContextTypes.DEFAULT_TYPE):
    """Напоминание после истечения триала"""
    job = context.job
    telegram_id = job.data['telegram_id']

    message = (
        "⏰ Твой пробный период истёк\n\n"
        "Для продолжения использования всех функций оформи подписку:\n\n"
        "💎 449₽/месяц\n\n"
        "Тебе будут снова доступны:\n"
        "• Трекинг калорий и БЖУ\n"
        "• Рацион питания\n"
        "• Планы тренировок\n"
        "• Аналитика прогресса\n"
        "• И многое другое!"
    )

    keyboard = [
        [InlineKeyboardButton("💰 Оформить подписку", callback_data="sub_premium")]
    ]

    await context.bot.send_message(
        chat_id=telegram_id,
        text=message,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_remind_later(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопки 'Напомнить позже'"""
    query = update.callback_query
    await query.answer()

    telegram_id = query.from_user.id

    # Планируем напоминание через 12 часов
    context.job_queue.run_once(
        send_day5_reminder,
        when=12 * 60 * 60,  # 12 часов в секундах
        data={'telegram_id': telegram_id},
        name=f'remind_later_{telegram_id}'
    )

    await query.edit_message_text(
        "✅ Хорошо, я напомню тебе через 12 часов!"
    )

async def handle_decline_sub(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопки 'Нет, спасибо'"""
    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        "😢 Жаль, что ты отказываешься.\n\n"
        "Если передумаешь - подписку можно оформить в любой момент через /subscribe"
    )

async def check_subscription_access(telegram_id, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """
    Проверка доступа пользователя к функциям бота
    Возвращает True если есть активная подписка, False если нет
    """
    is_active, sub_type = database.check_subscription(telegram_id)

    if not is_active:
        # Отправляем сообщение о необходимости подписки
        message = (
            "⏰ Твой пробный период истёк\n\n"
            "Для продолжения использования всех функций оформи подписку:\n\n"
            "💎 449₽/месяц"
        )

        keyboard = [
            [InlineKeyboardButton("💰 Оформить подписку", callback_data="sub_premium")]
        ]

        await context.bot.send_message(
            chat_id=telegram_id,
            text=message,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        return False

    return True
