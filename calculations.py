import config

def calculate_bmr(gender, weight, height, age):
    """
    Расчёт базового метаболизма (BMR) по формуле Миффлина-Сан Жеора

    Args:
        gender: 'male' или 'female'
        weight: вес в кг
        height: рост в см
        age: возраст в годах

    Returns:
        BMR (float)
    """
    bmr = 10 * weight + 6.25 * height - 5 * age

    if gender == 'male':
        bmr += 5
    else:  # female
        bmr -= 161

    return bmr

def calculate_tdee(bmr, activity_level):
    """
    Расчёт суточной нормы калорий (TDEE)

    Args:
        bmr: базовый метаболизм
        activity_level: уровень активности ('minimal', 'light', 'moderate', 'high', 'extreme')

    Returns:
        TDEE (float)
    """
    coefficient = config.ACTIVITY_COEFFICIENTS[activity_level]
    return bmr * coefficient

def calculate_target_calories(tdee, goal):
    """
    Корректировка калорий под цель

    Args:
        tdee: суточная норма калорий
        goal: цель ('lose', 'maintain', 'gain')

    Returns:
        Целевые калории (int)
    """
    coefficient = config.GOAL_COEFFICIENTS[goal]
    return round(tdee * coefficient)

def calculate_macros(calories):
    """
    Расчёт макронутриентов (БЖУ) в граммах

    Args:
        calories: целевые калории

    Returns:
        dict с ключами 'protein', 'fat', 'carbs' (все int)
    """
    protein_calories = calories * config.MACRO_DISTRIBUTION['protein']
    fat_calories = calories * config.MACRO_DISTRIBUTION['fat']
    carbs_calories = calories * config.MACRO_DISTRIBUTION['carbs']

    protein_grams = round(protein_calories / config.MACRO_CALORIES['protein'])
    fat_grams = round(fat_calories / config.MACRO_CALORIES['fat'])
    carbs_grams = round(carbs_calories / config.MACRO_CALORIES['carbs'])

    return {
        'protein': protein_grams,
        'fat': fat_grams,
        'carbs': carbs_grams
    }

def calculate_water_intake(weight, activity_level, goal):
    """
    Расчёт суточной нормы воды в миллилитрах

    Базовая формула: 30-35 мл на кг веса
    + корректировки на активность и цель

    Args:
        weight: вес в кг
        activity_level: уровень активности
        goal: цель ('lose', 'maintain', 'gain')

    Returns:
        Норма воды в мл (int)
    """
    # Базовый расчет: 35 мл на кг для активных, 30 мл для малоактивных
    if activity_level in ['high', 'extreme']:
        base_water = weight * 35
    elif activity_level in ['moderate']:
        base_water = weight * 33
    else:  # minimal, light
        base_water = weight * 30

    # Дополнительная вода при похудении (помогает выводить продукты распада)
    if goal == 'lose':
        base_water += 500

    # Дополнительная вода при наборе массы (для синтеза белка)
    elif goal == 'gain':
        base_water += 300

    # Округляем до 100 мл для удобства
    return round(base_water / 100) * 100

def calculate_all(gender, weight, height, age, activity_level, goal):
    """
    Полный расчёт всех параметров

    Returns:
        dict со всеми расчётными значениями
    """
    bmr = calculate_bmr(gender, weight, height, age)
    tdee = calculate_tdee(bmr, activity_level)
    target_calories = calculate_target_calories(tdee, goal)
    macros = calculate_macros(target_calories)
    water_intake = calculate_water_intake(weight, activity_level, goal)

    return {
        'bmr': bmr,
        'tdee': tdee,
        'target_calories': target_calories,
        'protein': macros['protein'],
        'fat': macros['fat'],
        'carbs': macros['carbs'],
        'water': water_intake
    }
