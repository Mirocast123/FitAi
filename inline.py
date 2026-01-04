from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def get_gender_keyboard():
    """Клавиатура выбора пола"""
    keyboard = [
        [
            InlineKeyboardButton("👨 Мужской", callback_data="gender_male"),
            InlineKeyboardButton("👩 Женский", callback_data="gender_female")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_goal_keyboard():
    """Клавиатура выбора цели"""
    keyboard = [
        [InlineKeyboardButton("🔥 Похудение", callback_data="goal_lose")],
        [InlineKeyboardButton("⚖️ Поддержание веса", callback_data="goal_maintain")],
        [InlineKeyboardButton("💪 Набор массы", callback_data="goal_gain")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_activity_keyboard():
    """Клавиатура выбора уровня активности"""
    keyboard = [
        [InlineKeyboardButton("😴 Минимальный (нет тренировок)", callback_data="activity_minimal")],
        [InlineKeyboardButton("🚶 Лёгкий (1-3 раза/неделю)", callback_data="activity_light")],
        [InlineKeyboardButton("🏃 Средний (3-5 раз/неделю)", callback_data="activity_moderate")],
        [InlineKeyboardButton("🏋️ Высокий (5-7 раз/неделю)", callback_data="activity_high")],
        [InlineKeyboardButton("🔥 Экстремальный (2 раза/день)", callback_data="activity_extreme")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_subscription_keyboard():
    """Клавиатура выбора подписки"""
    keyboard = [
        [InlineKeyboardButton("🎁 Активировать 7 дней БЕСПЛАТНО", callback_data="sub_trial")],
        [InlineKeyboardButton("⭐ Купить подписку (449₽/мес)", callback_data="sub_premium")]
    ]
    return InlineKeyboardMarkup(keyboard)
