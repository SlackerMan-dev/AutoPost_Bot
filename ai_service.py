import httpx
import json
from typing import List, Dict, Optional
from config import OPENAI_API_KEY, ANTHROPIC_API_KEY, AI_MODELS

class AIService:
    def __init__(self):
        self.openai_key = OPENAI_API_KEY
        self.anthropic_key = ANTHROPIC_API_KEY
    
    async def generate_posts(
        self, 
        provider: str, 
        model: str, 
        prompt: str, 
        channel_description: str,
        recent_posts: List[str],
        topic: Optional[str] = None,
        count: int = 3
    ) -> Dict:
        """Генерирует посты для канала с помощью ИИ"""
        
        if provider == "openai":
            return await self._generate_with_openai(model, prompt, channel_description, recent_posts, topic, count)
        elif provider == "anthropic":
            return await self._generate_with_anthropic(model, prompt, channel_description, recent_posts, topic, count)
        else:
            raise ValueError(f"Неподдерживаемый провайдер ИИ: {provider}")
    
    async def _generate_with_openai(self, model: str, prompt: str, channel_description: str, recent_posts: List[str], topic: Optional[str], count: int) -> Dict:
        """Генерация постов через OpenAI"""
        
        system_prompt = f"""
        Ты эксперт по созданию контента для Telegram каналов.
        
        Описание канала: {channel_description}
        
        Промт для канала: {prompt}
        
        Недавние посты в канале:
        {chr(10).join(recent_posts[-5:]) if recent_posts else "Нет недавних постов"}
        
        Создай {count} уникальных поста для этого канала.
        {f"Тема постов: {topic}" if topic else "Выбери актуальные темы самостоятельно"}
        
        Каждый пост должен быть:
        - Интересным и вовлекающим
        - Соответствующим тематике канала
        - Уникальным (не повторять недавние посты)
        - Оптимальной длины для Telegram (не слишком длинным)
        
        Верни результат в формате JSON:
        {{
            "posts": ["пост1", "пост2", "пост3"],
            "topics": ["тема1", "тема2", "тема3"]
        }}
        """
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.openai_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": "Создай посты для канала"}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 2000
                }
            )
            
            if response.status_code != 200:
                raise Exception(f"Ошибка OpenAI API: {response.text}")
            
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # Если ИИ вернул не JSON, попробуем извлечь посты
                posts = content.split('\n')
                posts = [post.strip() for post in posts if post.strip() and not post.startswith('#')]
                return {
                    "posts": posts[:count],
                    "topics": [f"Тема {i+1}" for i in range(min(len(posts), count))]
                }
    
    async def _generate_with_anthropic(self, model: str, prompt: str, channel_description: str, recent_posts: List[str], topic: Optional[str], count: int) -> Dict:
        """Генерация постов через Anthropic"""
        
        system_prompt = f"""
        Ты эксперт по созданию контента для Telegram каналов.
        
        Описание канала: {channel_description}
        
        Промт для канала: {prompt}
        
        Недавние посты в канале:
        {chr(10).join(recent_posts[-5:]) if recent_posts else "Нет недавних постов"}
        
        Создай {count} уникальных поста для этого канала.
        {f"Тема постов: {topic}" if topic else "Выбери актуальные темы самостоятельно"}
        
        Каждый пост должен быть:
        - Интересным и вовлекающим
        - Соответствующим тематике канала
        - Уникальным (не повторять недавние посты)
        - Оптимальной длины для Telegram (не слишком длинным)
        
        Верни результат в формате JSON:
        {{
            "posts": ["пост1", "пост2", "пост3"],
            "topics": ["тема1", "тема2", "тема3"]
        }}
        """
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.anthropic_key,
                    "Content-Type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json={
                    "model": model,
                    "max_tokens": 2000,
                    "system": system_prompt,
                    "messages": [
                        {"role": "user", "content": "Создай посты для канала"}
                    ]
                }
            )
            
            if response.status_code != 200:
                raise Exception(f"Ошибка Anthropic API: {response.text}")
            
            result = response.json()
            content = result["content"][0]["text"]
            
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # Если ИИ вернул не JSON, попробуем извлечь посты
                posts = content.split('\n')
                posts = [post.strip() for post in posts if post.strip() and not post.startswith('#')]
                return {
                    "posts": posts[:count],
                    "topics": [f"Тема {i+1}" for i in range(min(len(posts), count))]
                }
    
    def get_available_models(self, provider: str) -> List[Dict]:
        """Возвращает доступные модели для провайдера"""
        if provider in AI_MODELS:
            return [
                {"id": model_id, "name": model_name}
                for model_id, model_name in AI_MODELS[provider].items()
            ]
        return []
    
    async def analyze_channel_content(self, posts: List[str]) -> Dict:
        """Анализирует контент канала для понимания тематики"""
        if not posts:
            return {"topics": [], "style": "unknown", "avg_length": 0}
        
        # Простой анализ контента
        topics = []
        total_length = 0
        
        for post in posts:
            total_length += len(post)
            # Простое извлечение ключевых слов
            words = post.lower().split()
            topics.extend([word for word in words if len(word) > 4])
        
        # Подсчет частоты тем
        topic_freq = {}
        for topic in topics:
            topic_freq[topic] = topic_freq.get(topic, 0) + 1
        
        # Топ-5 тем
        top_topics = sorted(topic_freq.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            "topics": [topic for topic, freq in top_topics],
            "style": "informative" if total_length / len(posts) > 100 else "brief",
            "avg_length": total_length // len(posts)
        }

