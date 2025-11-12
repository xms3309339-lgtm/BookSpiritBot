from telegram import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_main_keyboard():
    """Главная клавиатура меню"""
    keyboard = [
        [KeyboardButton("📚 Получить книгу по настроению")],
        [KeyboardButton("📊 Моя статистика"), KeyboardButton("💌 Оставить отзыв")],
        [KeyboardButton("ℹ️ Помощь")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, input_field_placeholder="Выберите действие...")

def get_book_keyboard(book_title, book_author):
    """Клавиатура для рекомендации книги"""
    keyboard = [
        [
            InlineKeyboardButton("📗 Найти в OZON", url=f"https://ozon.ru/search?text={book_title}"),
            InlineKeyboardButton("📘 Найти в Литрес", url=f"https://litres.ru/search?q={book_title}")
        ],
        [
            InlineKeyboardButton("🔄 Новый запрос", callback_data="new_request")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)