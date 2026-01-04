import sqlite3
from datetime import datetime, timedelta
import config

def init_db():
    """Инициализация базы данных"""
    conn = sqlite3.connect(config.DATABASE_NAME)
    cursor = conn.cursor()

    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER UNIQUE NOT NULL,
            first_name TEXT,
            gender TEXT NOT NULL,
            age INTEGER NOT NULL,
            height INTEGER NOT NULL,
            weight REAL NOT NULL,
            goal TEXT NOT NULL,
            activity_level TEXT NOT NULL,
            bmr REAL NOT NULL,
            tdee REAL NOT NULL,
            target_calories INTEGER NOT NULL,
            target_protein INTEGER NOT NULL,
            target_fat INTEGER NOT NULL,
            target_carbs INTEGER NOT NULL,
            water_intake INTEGER NOT NULL,
            subscription_type TEXT DEFAULT 'none',
            subscription_end_date TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Таблица замеров тела
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS body_measurements (
            measurement_id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER NOT NULL,
            weight REAL,
            chest REAL,
            waist REAL,
            hips REAL,
            arm REAL,
            measurement_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (telegram_id) REFERENCES users (telegram_id)
        )
    ''')

    # Таблица фотографий прогресса
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS progress_photos (
            photo_id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER NOT NULL,
            photo_file_id TEXT NOT NULL,
            photo_type TEXT NOT NULL,
            photo_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (telegram_id) REFERENCES users (telegram_id)
        )
    ''')

    conn.commit()
    conn.close()

def save_user_profile(telegram_id, first_name, gender, age, height, weight, 
                      goal, activity_level, bmr, tdee, target_calories, 
                      target_protein, target_fat, target_carbs, water_intake):
    """Сохранение профиля пользователя"""
    conn = sqlite3.connect(config.DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT OR REPLACE INTO users 
        (telegram_id, first_name, gender, age, height, weight, goal, 
         activity_level, bmr, tdee, target_calories, target_protein, 
         target_fat, target_carbs, water_intake, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (telegram_id, first_name, gender, age, height, weight, goal,
          activity_level, bmr, tdee, target_calories, target_protein,
          target_fat, target_carbs, water_intake, datetime.now()))

    conn.commit()
    conn.close()

def activate_trial(telegram_id):
    """Активация пробного периода"""
    conn = sqlite3.connect(config.DATABASE_NAME)
    cursor = conn.cursor()

    end_date = datetime.now() + timedelta(days=config.TRIAL_DAYS)

    cursor.execute('''
        UPDATE users 
        SET subscription_type = 'trial', subscription_end_date = ?
        WHERE telegram_id = ?
    ''', (end_date, telegram_id))

    conn.commit()
    conn.close()

    return end_date

def activate_premium(telegram_id, months=1):
    """Активация премиум подписки"""
    conn = sqlite3.connect(config.DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute('SELECT subscription_end_date FROM users WHERE telegram_id = ?', (telegram_id,))
    result = cursor.fetchone()

    if result and result[0]:
        current_end = datetime.fromisoformat(result[0])
        if current_end > datetime.now():
            end_date = current_end + timedelta(days=30 * months)
        else:
            end_date = datetime.now() + timedelta(days=30 * months)
    else:
        end_date = datetime.now() + timedelta(days=30 * months)

    cursor.execute('''
        UPDATE users 
        SET subscription_type = 'premium', subscription_end_date = ?
        WHERE telegram_id = ?
    ''', (end_date, telegram_id))

    conn.commit()
    conn.close()

    return end_date

def save_body_measurements(telegram_id, weight=None, chest=None, waist=None, hips=None, arm=None):
    """Сохранение замеров тела"""
    conn = sqlite3.connect(config.DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO body_measurements 
        (telegram_id, weight, chest, waist, hips, arm, measurement_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (telegram_id, weight, chest, waist, hips, arm, datetime.now()))

    conn.commit()
    conn.close()

def save_progress_photo(telegram_id, photo_file_id, photo_type):
    """
    Сохранение фото прогресса
    photo_type: 'front', 'side', 'back'
    """
    conn = sqlite3.connect(config.DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO progress_photos 
        (telegram_id, photo_file_id, photo_type, photo_date)
        VALUES (?, ?, ?, ?)
    ''', (telegram_id, photo_file_id, photo_type, datetime.now()))

    conn.commit()
    conn.close()

def get_latest_measurements(telegram_id):
    """Получение последних замеров пользователя"""
    conn = sqlite3.connect(config.DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT weight, chest, waist, hips, arm, measurement_date 
        FROM body_measurements 
        WHERE telegram_id = ? 
        ORDER BY measurement_date DESC 
        LIMIT 1
    ''', (telegram_id,))

    result = cursor.fetchone()
    conn.close()

    return result

def get_progress_photos(telegram_id, limit=3):
    """Получение последних фото прогресса"""
    conn = sqlite3.connect(config.DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT photo_file_id, photo_type, photo_date 
        FROM progress_photos 
        WHERE telegram_id = ? 
        ORDER BY photo_date DESC 
        LIMIT ?
    ''', (telegram_id, limit))

    results = cursor.fetchall()
    conn.close()

    return results

def get_user_profile(telegram_id):
    """Получение профиля пользователя"""
    conn = sqlite3.connect(config.DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM users WHERE telegram_id = ?', (telegram_id,))
    user = cursor.fetchone()

    conn.close()
    return user

def check_subscription(telegram_id):
    """Проверка активности подписки"""
    conn = sqlite3.connect(config.DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT subscription_type, subscription_end_date 
        FROM users WHERE telegram_id = ?
    ''', (telegram_id,))

    result = cursor.fetchone()
    conn.close()

    if not result:
        return False, None

    sub_type, end_date = result

    if not end_date:
        return False, None

    end_date = datetime.fromisoformat(end_date)

    if end_date > datetime.now():
        return True, sub_type

    return False, None
