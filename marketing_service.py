import httpx
import re
from typing import List, Dict
from sqlalchemy.orm import Session
from database import Channel, MarketingChannel

class MarketingService:
    def __init__(self):
        self.telegram_search_urls = [
            "https://t.me/s/",
            "https://t.me/",
        ]
    
    async def find_marketing_channels(self, user_channels: List[Channel], count_per_channel: int = 5) -> Dict[int, List[MarketingChannel]]:
        """Находит каналы для рекламы для каждого из каналов пользователя"""
        results = {}
        
        for channel in user_channels:
            # Определяем категорию канала на основе описания и промта
            category = self._determine_channel_category(channel)
            
            # Ищем подходящие каналы
            marketing_channels = await self._search_telegram_channels(category, count_per_channel)
            
            # Создаем объекты MarketingChannel
            marketing_objects = []
            for mc_data in marketing_channels:
                marketing_channel = MarketingChannel(
                    channel_username=mc_data["username"],
                    channel_name=mc_data["name"],
                    description=mc_data["description"],
                    subscribers_count=mc_data["subscribers"],
                    engagement_rate=mc_data["engagement"],
                    category=category,
                    recommended_for_channel_id=channel.id,
                    is_verified=mc_data.get("verified", False)
                )
                marketing_objects.append(marketing_channel)
            
            results[channel.id] = marketing_objects
        
        return results
    
    def _determine_channel_category(self, channel: Channel) -> str:
        """Определяет категорию канала на основе его описания и промта"""
        text = f"{channel.description or ''} {channel.ai_prompt or ''}".lower()
        
        categories = {
            "технологии": ["технологии", "программирование", "it", "разработка", "код", "софт", "гаджеты"],
            "бизнес": ["бизнес", "предпринимательство", "стартап", "инвестиции", "финансы", "экономика"],
            "образование": ["образование", "учеба", "курсы", "обучение", "знания", "наука"],
            "развлечения": ["развлечения", "юмор", "мемы", "игры", "фильмы", "музыка"],
            "здоровье": ["здоровье", "медицина", "спорт", "фитнес", "диета", "красота"],
            "новости": ["новости", "политика", "события", "происшествия", "мир"],
            "путешествия": ["путешествия", "туризм", "страны", "города", "отдых"],
            "кулинария": ["кулинария", "рецепты", "еда", "готовка", "рестораны"],
            "мода": ["мода", "стиль", "одежда", "красота", "тренды"],
            "спорт": ["спорт", "футбол", "хоккей", "баскетбол", "теннис", "олимпиада"]
        }
        
        for category, keywords in categories.items():
            if any(keyword in text for keyword in keywords):
                return category
        
        return "общее"
    
    async def _search_telegram_channels(self, category: str, count: int) -> List[Dict]:
        """Ищет каналы в Telegram по категории"""
        # В реальном приложении здесь должен быть поиск через Telegram API
        # или парсинг публичных каталогов каналов
        
        # Для демонстрации возвращаем моковые данные
        mock_channels = {
            "технологии": [
                {
                    "username": "technews",
                    "name": "Tech News",
                    "description": "Последние новости из мира технологий",
                    "subscribers": 50000,
                    "engagement": 85,
                    "verified": True
                },
                {
                    "username": "programming_tips",
                    "name": "Programming Tips",
                    "description": "Советы по программированию и разработке",
                    "subscribers": 25000,
                    "engagement": 92,
                    "verified": False
                },
                {
                    "username": "ai_news",
                    "name": "AI News",
                    "description": "Новости об искусственном интеллекте",
                    "subscribers": 75000,
                    "engagement": 78,
                    "verified": True
                },
                {
                    "username": "startup_news",
                    "name": "Startup News",
                    "description": "Новости стартапов и венчурных инвестиций",
                    "subscribers": 30000,
                    "engagement": 88,
                    "verified": False
                },
                {
                    "username": "cybersecurity",
                    "name": "Cybersecurity",
                    "description": "Безопасность в IT и киберзащита",
                    "subscribers": 40000,
                    "engagement": 90,
                    "verified": True
                }
            ],
            "бизнес": [
                {
                    "username": "business_insights",
                    "name": "Business Insights",
                    "description": "Инсайты для бизнеса и предпринимательства",
                    "subscribers": 60000,
                    "engagement": 82,
                    "verified": True
                },
                {
                    "username": "investment_tips",
                    "name": "Investment Tips",
                    "description": "Советы по инвестированию",
                    "subscribers": 35000,
                    "engagement": 75,
                    "verified": False
                },
                {
                    "username": "entrepreneur_life",
                    "name": "Entrepreneur Life",
                    "description": "Жизнь предпринимателя",
                    "subscribers": 45000,
                    "engagement": 88,
                    "verified": True
                },
                {
                    "username": "marketing_tips",
                    "name": "Marketing Tips",
                    "description": "Советы по маркетингу",
                    "subscribers": 55000,
                    "engagement": 85,
                    "verified": False
                },
                {
                    "username": "finance_news",
                    "name": "Finance News",
                    "description": "Финансовые новости",
                    "subscribers": 70000,
                    "engagement": 80,
                    "verified": True
                }
            ],
            "образование": [
                {
                    "username": "education_news",
                    "name": "Education News",
                    "description": "Новости образования",
                    "subscribers": 40000,
                    "engagement": 90,
                    "verified": True
                },
                {
                    "username": "online_courses",
                    "name": "Online Courses",
                    "description": "Онлайн курсы и обучение",
                    "subscribers": 65000,
                    "engagement": 85,
                    "verified": False
                },
                {
                    "username": "science_news",
                    "name": "Science News",
                    "description": "Научные новости и открытия",
                    "subscribers": 50000,
                    "engagement": 88,
                    "verified": True
                },
                {
                    "username": "language_learning",
                    "name": "Language Learning",
                    "description": "Изучение языков",
                    "subscribers": 30000,
                    "engagement": 92,
                    "verified": False
                },
                {
                    "username": "history_facts",
                    "name": "History Facts",
                    "description": "Интересные исторические факты",
                    "subscribers": 25000,
                    "engagement": 95,
                    "verified": True
                }
            ]
        }
        
        return mock_channels.get(category, mock_channels["технологии"])[:count]
    
    async def analyze_channel_for_advertising(self, channel_username: str) -> Dict:
        """Анализирует канал для рекламы"""
        # В реальном приложении здесь должен быть анализ через Telegram API
        return {
            "username": channel_username,
            "subscribers": 10000,
            "engagement_rate": 75,
            "avg_views": 5000,
            "posting_frequency": "daily",
            "content_quality": "high",
            "advertising_potential": "good"
        }
    
    def get_recommendations_for_channel(self, channel: Channel, marketing_channels: List[MarketingChannel]) -> List[Dict]:
        """Получает рекомендации по рекламе для конкретного канала"""
        recommendations = []
        
        for mc in marketing_channels:
            if mc.recommended_for_channel_id == channel.id:
                recommendations.append({
                    "channel_username": mc.channel_username,
                    "channel_name": mc.channel_name,
                    "subscribers": mc.subscribers_count,
                    "engagement": mc.engagement_rate,
                    "match_score": self._calculate_match_score(channel, mc),
                    "advertising_tips": self._get_advertising_tips(channel, mc)
                })
        
        return sorted(recommendations, key=lambda x: x["match_score"], reverse=True)
    
    def _calculate_match_score(self, user_channel: Channel, marketing_channel: MarketingChannel) -> int:
        """Вычисляет оценку совместимости каналов"""
        score = 0
        
        # Совпадение категорий
        user_category = self._determine_channel_category(user_channel)
        if user_category == marketing_channel.category:
            score += 50
        
        # Размер аудитории (предпочитаем каналы похожего размера)
        user_subscribers = 10000  # Примерное количество подписчиков
        if abs(user_subscribers - marketing_channel.subscribers_count) < user_subscribers * 0.5:
            score += 20
        
        # Уровень вовлеченности
        if marketing_channel.engagement_rate > 80:
            score += 20
        elif marketing_channel.engagement_rate > 60:
            score += 10
        
        # Верификация
        if marketing_channel.is_verified:
            score += 10
        
        return min(score, 100)
    
    def _get_advertising_tips(self, user_channel: Channel, marketing_channel: MarketingChannel) -> List[str]:
        """Получает советы по рекламе"""
        tips = []
        
        if marketing_channel.engagement_rate > 80:
            tips.append("Высокий уровень вовлеченности - отличный выбор для рекламы")
        
        if marketing_channel.subscribers_count > 50000:
            tips.append("Большая аудитория - хороший охват")
        elif marketing_channel.subscribers_count < 10000:
            tips.append("Небольшая, но активная аудитория - высокая конверсия")
        
        if marketing_channel.is_verified:
            tips.append("Верифицированный канал - надежный партнер")
        
        tips.append(f"Рекомендуемое время постинга: {self._get_optimal_posting_time()}")
        
        return tips
    
    def _get_optimal_posting_time(self) -> str:
        """Возвращает оптимальное время для постинга"""
        return "18:00-20:00 (вечернее время)"


