import asyncio
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from telegram import Bot
from telegram.error import TelegramError
from sqlalchemy.orm import Session
from database import Channel, Post, ChannelStatistics
from config import TELEGRAM_BOT_TOKEN

class TelegramService:
    def __init__(self):
        self.bot = Bot(token=TELEGRAM_BOT_TOKEN)
    
    async def get_channel_info(self, channel_id: str) -> Dict:
        """Получает информацию о канале"""
        try:
            chat = await self.bot.get_chat(f"@{channel_id}" if not channel_id.startswith('@') else channel_id)
            return {
                "id": str(chat.id),
                "title": chat.title,
                "username": chat.username,
                "description": chat.description,
                "member_count": chat.member_count if hasattr(chat, 'member_count') else 0
            }
        except TelegramError as e:
            raise Exception(f"Ошибка получения информации о канале: {e}")
    
    async def publish_post(
        self, 
        channel_id: str, 
        content: str, 
        media_type: Optional[str] = None,
        media_path: Optional[str] = None
    ) -> Dict:
        """Публикует пост в канале"""
        try:
            chat_id = f"@{channel_id}" if not channel_id.startswith('@') else channel_id
            
            if media_type == "photo" and media_path:
                message = await self.bot.send_photo(
                    chat_id=chat_id,
                    photo=open(media_path, 'rb'),
                    caption=content
                )
            elif media_type == "video" and media_path:
                message = await self.bot.send_video(
                    chat_id=chat_id,
                    video=open(media_path, 'rb'),
                    caption=content
                )
            elif media_type == "document" and media_path:
                message = await self.bot.send_document(
                    chat_id=chat_id,
                    document=open(media_path, 'rb'),
                    caption=content
                )
            else:
                message = await self.bot.send_message(
                    chat_id=chat_id,
                    text=content
                )
            
            return {
                "message_id": message.message_id,
                "published_at": datetime.utcnow(),
                "success": True
            }
        except TelegramError as e:
            raise Exception(f"Ошибка публикации поста: {e}")
    
    async def delete_post(self, channel_id: str, message_id: int) -> bool:
        """Удаляет пост из канала"""
        try:
            chat_id = f"@{channel_id}" if not channel_id.startswith('@') else channel_id
            await self.bot.delete_message(chat_id=chat_id, message_id=message_id)
            return True
        except TelegramError as e:
            raise Exception(f"Ошибка удаления поста: {e}")
    
    async def get_channel_statistics(self, channel_id: str) -> Dict:
        """Получает статистику канала"""
        try:
            chat = await self.bot.get_chat(f"@{channel_id}" if not channel_id.startswith('@') else channel_id)
            
            # Получаем последние сообщения для анализа
            messages = []
            async for message in self.bot.get_chat_history(chat_id=chat.id, limit=100):
                if message.text:
                    messages.append({
                        "text": message.text,
                        "date": message.date,
                        "views": getattr(message, 'views', 0)
                    })
            
            # Подсчитываем статистику
            total_views = sum(msg["views"] for msg in messages)
            avg_views = total_views // len(messages) if messages else 0
            
            return {
                "subscribers_count": chat.member_count if hasattr(chat, 'member_count') else 0,
                "posts_count": len(messages),
                "total_views": total_views,
                "avg_views": avg_views,
                "engagement_rate": self._calculate_engagement_rate(messages)
            }
        except TelegramError as e:
            raise Exception(f"Ошибка получения статистики: {e}")
    
    def _calculate_engagement_rate(self, messages: List[Dict]) -> int:
        """Вычисляет уровень вовлеченности"""
        if not messages:
            return 0
        
        # Простой расчет на основе просмотров
        total_views = sum(msg["views"] for msg in messages)
        avg_views = total_views // len(messages)
        
        # Нормализуем до 100
        if avg_views > 1000:
            return 100
        elif avg_views > 100:
            return (avg_views // 10)
        else:
            return avg_views
    
    async def schedule_post(
        self, 
        channel_id: str, 
        content: str, 
        scheduled_time: datetime,
        media_type: Optional[str] = None,
        media_path: Optional[str] = None
    ) -> bool:
        """Планирует отложенную публикацию поста"""
        # В реальном приложении здесь должна быть система очередей
        # Для простоты используем asyncio.sleep
        delay = (scheduled_time - datetime.utcnow()).total_seconds()
        
        if delay > 0:
            await asyncio.sleep(delay)
            await self.publish_post(channel_id, content, media_type, media_path)
            return True
        else:
            # Если время уже прошло, публикуем сразу
            await self.publish_post(channel_id, content, media_type, media_path)
            return True
    
    async def create_temporary_post(
        self, 
        channel_id: str, 
        content: str, 
        duration_hours: int,
        media_type: Optional[str] = None,
        media_path: Optional[str] = None
    ) -> Dict:
        """Создает временный пост"""
        # Публикуем пост
        result = await self.publish_post(channel_id, content, media_type, media_path)
        
        # Планируем удаление
        delete_time = datetime.utcnow() + timedelta(hours=duration_hours)
        asyncio.create_task(self._delete_temporary_post(
            channel_id, 
            result["message_id"], 
            delete_time
        ))
        
        return {
            **result,
            "temporary_until": delete_time
        }
    
    async def _delete_temporary_post(self, channel_id: str, message_id: int, delete_time: datetime):
        """Удаляет временный пост в назначенное время"""
        delay = (delete_time - datetime.utcnow()).total_seconds()
        if delay > 0:
            await asyncio.sleep(delay)
            await self.delete_post(channel_id, message_id)


