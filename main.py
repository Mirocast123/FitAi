import logging
from telegram import Update
from telegram.ext import Application, CallbackQueryHandler, PreCheckoutQueryHandler, MessageHandler, filters
import config
import database
from handlers.onboarding import (
    get_onboarding_handler,
    handle_trial_subscription,
    handle_premium_subscription,
    successful_payment_callback,
    skip_measurements_handler,
    skip_to_photos_handler
)
from handlers.reminders import (
    handle_remind_later,
    handle_decline_sub
)
from handlers.measurements import (
    get_measurements_handler,
    get_photos_handler
)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def precheckout_callback(update: Update, context):
    """Подтверждение платежа перед оплатой"""
    query = update.pre_checkout_query
    await query.answer(ok=True)

def main():
    """Главная функция для запуска бота"""
    # Инициализация базы данных
    database.init_db()
    logger.info("База данных инициализирована")

    # Создание приложения
    application = Application.builder().token(config.BOT_TOKEN).build()

    # Добавление обработчика онбординга
    application.add_handler(get_onboarding_handler())
    logger.info("Обработчик онбординга добавлен")

    # Добавление обработчиков замеров и фото
    application.add_handler(get_measurements_handler())
    application.add_handler(get_photos_handler())
    logger.info("Обработчики замеров и фото добавлены")

    # Добавление обработчиков подписки
    application.add_handler(CallbackQueryHandler(handle_trial_subscription, pattern='^sub_trial$'))
    application.add_handler(CallbackQueryHandler(handle_premium_subscription, pattern='^sub_premium$'))
    application.add_handler(CallbackQueryHandler(skip_measurements_handler, pattern='^skip_measurements$'))
    application.add_handler(CallbackQueryHandler(skip_to_photos_handler, pattern='^skip_to_photos$'))
    logger.info("Обработчики подписки добавлены")

    # Добавление обработчиков кнопок из напоминаний
    application.add_handler(CallbackQueryHandler(handle_remind_later, pattern='^remind_later$'))
    application.add_handler(CallbackQueryHandler(handle_decline_sub, pattern='^decline_sub$'))
    logger.info("Обработчики напоминаний добавлены")

    # Добавление обработчиков платежей
    application.add_handler(PreCheckoutQueryHandler(precheckout_callback))
    application.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_callback))
    logger.info("Обработчики платежей добавлены")

    # Запуск бота
    logger.info("Бот запущен")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
