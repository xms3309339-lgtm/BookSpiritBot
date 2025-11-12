import logging
from telegram import Update, ForceReply
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext, CallbackQueryHandler

from config import Config
from database import db
from openai_helper import get_book_recommendation
from keyboards import get_main_keyboard, get_book_keyboard

# Настраиваем логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class BookSpiritBot:
    def __init__(self):
        self.application = Application.builder().token(Config.TELEGRAM_TOKEN).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Настройка обработчиков команд"""
        # Команды
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("mood", self.mood_command))
        self.application.add_handler(CommandHandler("stats", self.stats_command))
        self.application.add_handler(CommandHandler("feedback", self.feedback_command))
        
        # Обработчики сообщений
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        # Обработчики кнопок
        self.application.add_handler(CallbackQueryHandler(self.handle_button_click))
        
        # Обработчики ошибок
        self.application.add_error_handler(self.error_handler)
    
    async def start_command(self, update: Update, context: CallbackContext):
        """Обработчик команды /start"""
        user = update.effective_user
        user_id = user.id
        
        # Добавляем пользователя в базу
        db.add_user(user_id, user.username, user.first_name)
        
        welcome_text = f"""
📖 *Добро пожаловать в BookSpirit, {user.first_name}!*

*Я — ваш персональный библиотерапевт.* 🎭

Я подбираю книги, которые станут именно тем, что нужно вашей душе прямо сейчас.

*Как это работает?*
1️⃣ Опишите свое настроение или состояние
2️⃣ Я проанализирую его с помощью ИИ  
3️⃣ Вы получите идеальную книгу-отражение

*Примеры запросов:*
• «Чувствую грусть и одиночество»
• «Устал от рутины, жажду приключений»
• «Нужна мотивация для новых свершений»

*Начните с команды* /mood *или просто опишите свое настроение!*
        """
        
        await update.message.reply_text(
            welcome_text,
            reply_markup=get_main_keyboard(),
            parse_mode='Markdown'
        )
    
    async def mood_command(self, update: Update, context: CallbackContext):
        """Обработчик команды /mood"""
        mood_text = """
🎭 *Расскажите о вашем настроении*

Опишите, что вы чувствуете, одним-двумя предложениями.

*Например:*
• «Чувствую тревогу и неуверенность в завтрашнем дне»
• «Хочу чего-то легкого и романтического»  
• «Устал от города, мечтаю о природе»
• «Нужна книга, которая заставит задуматься»

*Жду ваше описание...*
        """
        
        await update.message.reply_text(
            mood_text,
            parse_mode='Markdown',
            reply_markup=ForceReply(selective=True)
        )
    
    async def stats_command(self, update: Update, context: CallbackContext):
        """Обработчик команды /stats"""
        user_id = update.effective_user.id
        stats = db.get_user_stats(user_id)
        
        if stats['last_request']:
            last_book = stats['last_request']['book_title']
            last_date = stats['last_request']['created_at'][:10]
        else:
            last_book = "еще не было"
            last_date = "—"
        
        stats_text = f"""
📊 *Ваша статистика в BookSpirit*

• *Всего запросов:* {stats['total_requests']}
• *Последняя книга:* {last_book}
• *Дата последнего запроса:* {last_date}

*Продолжайте открывать новые книги!* 📖
        """
        
        await update.message.reply_text(
            stats_text,
            parse_mode='Markdown',
            reply_markup=get_main_keyboard()
        )
    
    async def feedback_command(self, update: Update, context: CallbackContext):
        """Обработчик команды /feedback"""
        feedback_text = """
💌 *Оставить отзыв*

Мы очень ценим ваше мнение! Пожалуйста, напишите:
• Ваши впечатления от бота
• Предложения по улучшению  
• Найденные ошибки
• Или просто пожелания

*Ваш отзыв поможет нам становиться лучше!*
        """
        
        await update.message.reply_text(
            feedback_text,
            parse_mode='Markdown',
            reply_markup=ForceReply(selective=True)
        )
        # Устанавливаем флаг, что ждем отзыв
        context.user_data['awaiting_feedback'] = True
    
    async def handle_message(self, update: Update, context: CallbackContext):
        """Обработка текстовых сообщений"""
        user_message = update.message.text
        user_id = update.effective_user.id
        
        # Проверяем, не является ли сообщение ответом на кнопку
        if user_message == "📚 Получить книгу по настроению":
            await self.mood_command(update, context)
            return
        
        elif user_message == "📊 Моя статистика":
            await self.stats_command(update, context)
            return
        
        elif user_message == "💌 Оставить отзыв":
            await self.feedback_command(update, context)
            return
        
        elif user_message == "ℹ️ Помощь":
            await self.help_command(update, context)
            return
        
        # Проверяем, не ждем ли мы отзыв
        if context.user_data.get('awaiting_feedback'):
            # Сохраняем отзыв
            db.add_feedback(user_id, user_message)
            context.user_data['awaiting_feedback'] = False
            
            await update.message.reply_text(
                "✅ *Спасибо за ваш отзыв!*\n\nМы обязательно его изучим и станем лучше благодаря вам!",
                parse_mode='Markdown',
                reply_markup=get_main_keyboard()
            )
            return
        
        # Если это не команда и не отзыв — значит, это описание настроения
        await update.message.reply_text("🔮 *Анализирую ваше настроение...*", parse_mode='Markdown')
        
        try:
            # Получаем рекомендацию от ИИ
            recommendation = get_book_recommendation(user_message)
            
            # Формируем красивый ответ
            response_text = f"""
📖 *Ваша книга-отражение:*

*«{recommendation['book_title']}»*  
✍️ *Автор:* {recommendation['book_author']}  
🎭 *Жанр:* {recommendation['genre']}

💫 *Почему именно эта книга?*  
{recommendation['reason']}

🏷️ *Ключевые слова:* #{' #'.join(recommendation['mood_keywords'])}
            """
            
            # Логируем запрос в базу
            db.log_request(
                user_id, 
                user_message, 
                recommendation['book_title'], 
                recommendation['book_author']
            )
            
            # Отправляем ответ с кнопками
            await update.message.reply_text(
                response_text,
                parse_mode='Markdown',
                reply_markup=get_book_keyboard(
                    recommendation['book_title'],
                    recommendation['book_author']
                )
            )
            
        except Exception as e:
            logger.error(f"Ошибка: {e}")
            await update.message.reply_text(
                "❌ *Произошла ошибка*\n\nПопробуйте еще раз через несколько минут.",
                parse_mode='Markdown',
                reply_markup=get_main_keyboard()
            )
    
    async def handle_button_click(self, update: Update, context: CallbackContext):
        """Обработка нажатий на кнопки"""
        query = update.callback_query
        await query.answer()
        
        callback_data = query.data
        
        if callback_data == "new_request":
            await query.edit_message_text(
                "🔄 *Новый запрос*\n\nОпишите ваше новое настроение:",
                parse_mode='Markdown'
            )
    
    async def help_command(self, update: Update, context: CallbackContext):
        """Помощь (вызывается из кнопки)"""
        help_text = """
🆘 *Помощь по использованию BookSpirit*

*Основные команды:*
/mood - Получить книгу по настроению
/stats - Посмотреть статистику
/feedback - Оставить отзыв

*Как получить рекомендацию?*
1. Нажмите «📚 Получить книгу по настроению»
2. Опишите свое состояние (2-3 предложения)
3. Получите персонализированную рекомендацию

*Примеры запросов:*
• «Чувствую грусть и одиночество»
• «Хочу вдохновения и мотивации»
• «Устал от работы, нужен отдых»
• «Мечтаю о путешествиях и приключениях»

*Проблемы?*
Напишите /feedback чтобы связаться с нами.
        """
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def error_handler(self, update: Update, context: CallbackContext):
        """Обработчик ошибок"""
        logger.error(msg="Exception while handling an update:", exc_info=context.error)
        
        try:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text="❌ Произошла непредвиденная ошибка. Попробуйте еще раз."
            )
        except Exception:
            pass
    
    def run(self):
        """Запуск бота"""
        logger.info("BookSpirit Bot запущен!")
        self.application.run_polling()

# Точка входа
if __name__ == "__main__":
    bot = BookSpiritBot()
    bot.run()