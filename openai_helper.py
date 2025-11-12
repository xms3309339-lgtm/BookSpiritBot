import openai
import json
from config import Config

# Настраиваем клиент OpenAI
client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)

def get_book_recommendation(user_mood):
    """Получаем рекомендацию книги от ИИ"""
    
    system_prompt = """
    Ты — мудрый литературный советник BookSpirit. Ты подбираешь книги по настроению пользователя.
    
    ТВОИ ПРАВИЛА:
    1. Подбирай ТОЛЬКО реально существующие книги известных авторов
    2. Книга должна психологически соответствовать настроению
    3. Отдавай предпочтение классике и качественной современной литературе
    4. Объяснение должно быть проницательным и поэтичным
    
    ФОРМАТ ОТВЕТА — строго JSON:
    {
        "book_title": "Название книги на русском",
        "book_author": "Автор книги на русском", 
        "reason": "2-3 предложения, почему эта книга идеально подходит для данного настроения",
        "genre": "Основной жанр",
        "mood_keywords": ["ключ1", "ключ2", "ключ3"]
    }
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Настроение пользователя: {user_mood}"}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        result_text = response.choices[0].message.content
        result = json.loads(result_text)
        return result
        
    except Exception as e:
        print(f"Ошибка OpenAI: {e}")
        # Возвращаем книгу по умолчанию при ошибке
        return {
            "book_title": "Маленький принц",
            "book_author": "Антуан де Сент-Экзюпери",
            "reason": "Эта книга — как луч света в трудные времена. Она напоминает о самом важном: дружбе, любви и ответственности за тех, кого приручили.",
            "genre": "Философская сказка",
            "mood_keywords": ["успокоение", "мудрость", "надежда"]
        }