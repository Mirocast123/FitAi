# Конфигурация бота

# Токен бота (замените на свой)
BOT_TOKEN = "8488519583:AAE3TQxXyFhIawnTF8tWYgl_5LozbRO6DqM"

# Настройки подписки
TRIAL_DAYS = 7  # Пробный период в днях
PREMIUM_PRICE_RUB = 449  # Цена премиум подписки в рублях
PREMIUM_PRICE_STARS = 300  # Цена в Telegram Stars (примерно 449₽)

# Коэффициенты активности
ACTIVITY_COEFFICIENTS = {
    'minimal': 1.2,
    'light': 1.375,
    'moderate': 1.55,
    'high': 1.725,
    'extreme': 1.9
}

# Коэффициенты корректировки под цель
GOAL_COEFFICIENTS = {
    'lose': 0.8,      # дефицит 20%
    'maintain': 1.0,  # без изменений
    'gain': 1.15      # профицит 15%
}

# Распределение макронутриентов (% от калорий)
MACRO_DISTRIBUTION = {
    'protein': 0.25,  # 25% на белки
    'fat': 0.25,      # 25% на жиры
    'carbs': 0.50     # 50% на углеводы
}

# Калорийность макронутриентов (ккал на грамм)
MACRO_CALORIES = {
    'protein': 4,
    'fat': 9,
    'carbs': 4
}

# Диапазоны валидации
VALIDATION_RANGES = {
    'age': (14, 100),
    'height': (140, 220),
    'weight': (40, 200)
}

# Названия для отображения
GOAL_NAMES = {
    'lose': 'Похудение',
    'maintain': 'Поддержание веса',
    'gain': 'Набор массы'
}

ACTIVITY_NAMES = {
    'minimal': 'Минимальный (нет тренировок)',
    'light': 'Лёгкий (1-3 раза/неделю)',
    'moderate': 'Средний (3-5 раз/неделю)',
    'high': 'Высокий (5-7 раз/неделю)',
    'extreme': 'Экстремальный (2 раза/день)'
}

GENDER_NAMES = {
    'male': 'Мужской',
    'female': 'Женский'
}

# Имя базы данных
DATABASE_NAME = 'fitness_bot.db'
