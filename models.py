from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# User models
class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Channel models
class ChannelCreate(BaseModel):
    channel_id: str
    channel_name: str
    channel_username: Optional[str] = None
    description: Optional[str] = None
    ai_prompt: Optional[str] = None
    ai_model: Optional[str] = None
    ai_provider: Optional[str] = None

class ChannelUpdate(BaseModel):
    channel_name: Optional[str] = None
    description: Optional[str] = None
    ai_prompt: Optional[str] = None
    ai_model: Optional[str] = None
    ai_provider: Optional[str] = None
    is_active: Optional[bool] = None

class ChannelResponse(BaseModel):
    id: int
    channel_id: str
    channel_name: str
    channel_username: Optional[str]
    description: Optional[str]
    ai_prompt: Optional[str]
    ai_model: Optional[str]
    ai_provider: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Post models
class PostCreate(BaseModel):
    content: str
    media_type: Optional[str] = None
    media_path: Optional[str] = None
    is_temporary: bool = False
    temporary_until: Optional[datetime] = None
    scheduled_at: Optional[datetime] = None

class PostUpdate(BaseModel):
    content: Optional[str] = None
    media_type: Optional[str] = None
    media_path: Optional[str] = None
    is_temporary: Optional[bool] = None
    temporary_until: Optional[datetime] = None
    scheduled_at: Optional[datetime] = None

class PostResponse(BaseModel):
    id: int
    channel_id: int
    content: str
    media_type: Optional[str]
    media_path: Optional[str]
    is_ai_generated: bool
    is_temporary: bool
    temporary_until: Optional[datetime]
    scheduled_at: Optional[datetime]
    published_at: Optional[datetime]
    status: str
    views: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# AI Key models
class AIKeyCreate(BaseModel):
    name: Optional[str] = None
    service: str  # openai, anthropic, yandex, telegram, email
    api_key: str
    is_active: bool = True

class AIKeyUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None

class AIKeyResponse(BaseModel):
    id: int
    name: Optional[str]
    provider: str  # для совместимости со старым кодом
    service: str
    api_key: str  # показываем частично скрытый ключ
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Statistics models
class ChannelStatisticsResponse(BaseModel):
    id: int
    channel_id: int
    date: datetime
    subscribers_count: int
    views_count: int
    posts_count: int
    engagement_rate: int
    
    class Config:
        from_attributes = True

# Marketing models
class MarketingChannelResponse(BaseModel):
    id: int
    channel_username: str
    channel_name: str
    description: Optional[str]
    subscribers_count: int
    engagement_rate: int
    category: Optional[str]
    recommended_for_channel_id: int
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# AI Generation models
class AIGenerationRequest(BaseModel):
    channel_id: int
    topic: Optional[str] = None
    count: int = 3

class AIGenerationResponse(BaseModel):
    posts: List[str]
    topics: List[str]

