from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from config import DATABASE_URL

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    channels = relationship("Channel", back_populates="owner")
    ai_keys = relationship("AIKey", back_populates="owner")

class Channel(Base):
    __tablename__ = "channels"
    
    id = Column(Integer, primary_key=True, index=True)
    channel_id = Column(String, unique=True, index=True)
    channel_name = Column(String)
    channel_username = Column(String)
    description = Column(Text)
    ai_prompt = Column(Text)
    ai_model = Column(String)
    ai_provider = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    owner_id = Column(Integer, ForeignKey("users.id"))
    
    # Relationships
    owner = relationship("User", back_populates="channels")
    posts = relationship("Post", back_populates="channel")
    statistics = relationship("ChannelStatistics", back_populates="channel")

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True)
    channel_id = Column(Integer, ForeignKey("channels.id"))
    content = Column(Text)
    media_type = Column(String)  # photo, video, document, None
    media_path = Column(String)
    is_ai_generated = Column(Boolean, default=False)
    is_temporary = Column(Boolean, default=False)
    temporary_until = Column(DateTime)
    scheduled_at = Column(DateTime)
    published_at = Column(DateTime)
    status = Column(String, default="draft")  # draft, scheduled, published, deleted
    views = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    channel = relationship("Channel", back_populates="posts")

class ChannelStatistics(Base):
    __tablename__ = "channel_statistics"
    
    id = Column(Integer, primary_key=True, index=True)
    channel_id = Column(Integer, ForeignKey("channels.id"))
    date = Column(DateTime, default=datetime.utcnow)
    subscribers_count = Column(Integer, default=0)
    views_count = Column(Integer, default=0)
    posts_count = Column(Integer, default=0)
    engagement_rate = Column(Integer, default=0)
    
    # Relationships
    channel = relationship("Channel", back_populates="statistics")

class AIKey(Base):
    __tablename__ = "ai_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)  # Название ключа
    provider = Column(String)  # openai, anthropic, etc. (для совместимости)
    service = Column(String)  # openai, anthropic, yandex, telegram, email
    api_key = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    owner_id = Column(Integer, ForeignKey("users.id"))
    
    # Relationships
    owner = relationship("User", back_populates="ai_keys")

class MarketingChannel(Base):
    __tablename__ = "marketing_channels"
    
    id = Column(Integer, primary_key=True, index=True)
    channel_username = Column(String)
    channel_name = Column(String)
    description = Column(Text)
    subscribers_count = Column(Integer)
    engagement_rate = Column(Integer)
    category = Column(String)
    recommended_for_channel_id = Column(Integer, ForeignKey("channels.id"))
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    recommended_for = relationship("Channel")

# Create tables
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

