import os
from supabase import create_client
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.supabase = self.init_supabase()
    
    def init_supabase(self):
        """Инициализация Supabase клиента"""
        try:
            from config import Config
            supabase_url = Config.SUPABASE_URL
            supabase_key = Config.SUPABASE_KEY
            
            return create_client(supabase_url, supabase_key)
        except Exception as e:
            logger.error(f"Supabase init error: {e}")
            return None
    
    def add_user(self, user_id, username, first_name):
        """Добавляем пользователя"""
        if not self.supabase:
            return
            
        try:
            self.supabase.table('users').upsert({
                'user_id': user_id,
                'username': username,
                'first_name': first_name
            }).execute()
        except Exception as e:
            logger.error(f"Add user error: {e}")
    
    def log_request(self, user_id, user_mood, book_title, book_author):
        """Логируем запрос пользователя"""
        if not self.supabase:
            return
            
        try:
            self.supabase.table('user_requests').insert({
                'user_id': user_id,
                'user_mood': user_mood,
                'book_title': book_title,
                'book_author': book_author
            }).execute()
        except Exception as e:
            logger.error(f"Log request error: {e}")
    
    def get_user_stats(self, user_id):
        """Получаем статистику пользователя"""
        if not self.supabase:
            return {'total_requests': 0, 'last_request': None}
            
        try:
            # Количество запросов
            count_response = self.supabase.table('user_requests')\
                .select('id', count='exact')\
                .eq('user_id', user_id)\
                .execute()
            
            # Последний запрос
            last_response = self.supabase.table('user_requests')\
                .select('book_title, created_at')\
                .eq('user_id', user_id)\
                .order('created_at', desc=True)\
                .limit(1)\
                .execute()
            
            total_requests = len(count_response.data) if count_response.data else 0
            last_request = last_response.data[0] if last_response.data else None
            
            return {
                'total_requests': total_requests,
                'last_request': last_request
            }
        except Exception as e:
            logger.error(f"Get stats error: {e}")
            return {'total_requests': 0, 'last_request': None}
    
    def add_feedback(self, user_id, feedback_text):
        """Сохраняем отзыв"""
        if not self.supabase:
            return
            
        try:
            self.supabase.table('feedback').insert({
                'user_id': user_id,
                'feedback_text': feedback_text
            }).execute()
        except Exception as e:
            logger.error(f"Add feedback error: {e}")

# Глобальный экземпляр базы данных
db = Database()