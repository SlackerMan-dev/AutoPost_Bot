from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional
import os
import shutil

from database import get_db, User, Channel, Post, AIKey, ChannelStatistics, MarketingChannel
from models import *
from auth import get_current_user, create_access_token, verify_password, get_password_hash
from ai_service import AIService
from telegram_service import TelegramService
from marketing_service import MarketingService
from web_routes import router as web_router

app = FastAPI(title="Telegram Bot Management Service", version="1.0.0")

# Create directories first
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Include web routes
app.include_router(web_router)

# Services
ai_service = AIService()
telegram_service = TelegramService()
marketing_service = MarketingService()

# Authentication endpoints
@app.post("/auth/register", response_model=UserResponse)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    """Регистрация нового пользователя"""
    # Проверяем, существует ли пользователь
    existing_user = db.query(User).filter(User.username == user.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким именем уже существует"
        )
    
    # Создаем нового пользователя
    hashed_password = get_password_hash(user.password)
    db_user = User(username=user.username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

@app.post("/auth/login")
async def login(user: UserLogin, db: Session = Depends(get_db)):
    """Вход в систему"""
    # Проверяем пользователя
    db_user = db.query(User).filter(User.username == user.username).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверное имя пользователя или пароль"
        )
    
    # Создаем токен
    access_token = create_access_token(data={"sub": str(db_user.id)})
    
    from fastapi import Response
    from fastapi.responses import JSONResponse
    
    # Создаем словарь пользователя вручную для совместимости
    user_dict = {
        "id": db_user.id,
        "username": db_user.username,
        "created_at": db_user.created_at.isoformat() if db_user.created_at else None
    }
    
    response_data = {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_dict
    }
    
    response = JSONResponse(content=response_data)
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,  # Установите True для HTTPS
        samesite="lax"
    )
    
    return response

# Channel management endpoints
@app.post("/channels", response_model=ChannelResponse)
async def create_channel(
    channel: ChannelCreate,
    current_user: User = Depends(get_current_user()),
    db: Session = Depends(get_db)
):
    """Добавление нового канала"""
    try:
        # Получаем информацию о канале через Telegram API
        channel_info = await telegram_service.get_channel_info(channel.channel_id)
        
        # Создаем канал в базе данных
        db_channel = Channel(
            channel_id=channel_info["id"],
            channel_name=channel_info["title"],
            channel_username=channel_info["username"],
            description=channel.description or channel_info["description"],
            ai_prompt=channel.ai_prompt,
            ai_model=channel.ai_model,
            ai_provider=channel.ai_provider,
            owner_id=current_user.id
        )
        
        db.add(db_channel)
        db.commit()
        db.refresh(db_channel)
        
        return db_channel
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ошибка добавления канала: {str(e)}"
        )

@app.get("/channels", response_model=List[ChannelResponse])
async def get_channels(
    request: Request,
    current_user: User = Depends(get_current_user("cookie")),
    db: Session = Depends(get_db)
):
    """Получение списка каналов пользователя"""
    channels = db.query(Channel).filter(Channel.owner_id == current_user.id).all()
    return channels

@app.get("/channels/{channel_id}", response_model=ChannelResponse)
async def get_channel(
    channel_id: int,
    current_user: User = Depends(get_current_user()),
    db: Session = Depends(get_db)
):
    """Получение информации о канале"""
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.owner_id == current_user.id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Канал не найден"
        )
    
    return channel

@app.put("/channels/{channel_id}", response_model=ChannelResponse)
async def update_channel(
    channel_id: int,
    channel_update: ChannelUpdate,
    current_user: User = Depends(get_current_user()),
    db: Session = Depends(get_db)
):
    """Обновление информации о канале"""
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.owner_id == current_user.id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Канал не найден"
        )
    
    # Обновляем поля
    for field, value in channel_update.dict(exclude_unset=True).items():
        setattr(channel, field, value)
    
    db.commit()
    db.refresh(channel)
    
    return channel

@app.delete("/channels/{channel_id}")
async def delete_channel(
    channel_id: int,
    current_user: User = Depends(get_current_user()),
    db: Session = Depends(get_db)
):
    """Удаление канала"""
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.owner_id == current_user.id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Канал не найден"
        )
    
    db.delete(channel)
    db.commit()
    
    return {"message": "Канал успешно удален"}

# Post management endpoints
@app.post("/channels/{channel_id}/posts", response_model=PostResponse)
async def create_post(
    channel_id: int,
    content: str = Form(...),
    media_type: Optional[str] = Form(None),
    media_file: Optional[UploadFile] = File(None),
    is_temporary: bool = Form(False),
    temporary_hours: Optional[int] = Form(None),
    scheduled_at: Optional[datetime] = Form(None),
    current_user: User = Depends(get_current_user()),
    db: Session = Depends(get_db)
):
    """Создание нового поста"""
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.owner_id == current_user.id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Канал не найден"
        )
    
    # Обработка медиа файла
    media_path = None
    if media_file:
        media_path = f"uploads/{channel_id}_{datetime.now().timestamp()}_{media_file.filename}"
        with open(media_path, "wb") as buffer:
            shutil.copyfileobj(media_file.file, buffer)
    
    # Определяем время удаления для временного поста
    temporary_until = None
    if is_temporary and temporary_hours:
        temporary_until = datetime.utcnow() + timedelta(hours=temporary_hours)
    
    # Создаем пост в базе данных
    db_post = Post(
        channel_id=channel_id,
        content=content,
        media_type=media_type,
        media_path=media_path,
        is_temporary=is_temporary,
        temporary_until=temporary_until,
        scheduled_at=scheduled_at,
        status="draft"
    )
    
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    
    return db_post

@app.get("/channels/{channel_id}/posts", response_model=List[PostResponse])
async def get_posts(
    channel_id: int,
    current_user: User = Depends(get_current_user()),
    db: Session = Depends(get_db)
):
    """Получение постов канала"""
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.owner_id == current_user.id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Канал не найден"
        )
    
    posts = db.query(Post).filter(Post.channel_id == channel_id).order_by(Post.created_at.desc()).all()
    return posts

@app.post("/channels/{channel_id}/posts/{post_id}/publish")
async def publish_post(
    channel_id: int,
    post_id: int,
    current_user: User = Depends(get_current_user()),
    db: Session = Depends(get_db)
):
    """Публикация поста"""
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.owner_id == current_user.id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Канал не найден"
        )
    
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.channel_id == channel_id
    ).first()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пост не найден"
        )
    
    try:
        # Публикуем пост
        result = await telegram_service.publish_post(
            channel.channel_username,
            post.content,
            post.media_type,
            post.media_path
        )
        
        # Обновляем статус поста
        post.status = "published"
        post.published_at = result["published_at"]
        db.commit()
        
        return {"message": "Пост успешно опубликован", "result": result}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ошибка публикации: {str(e)}"
        )

@app.delete("/channels/{channel_id}/posts/{post_id}")
async def delete_post(
    channel_id: int,
    post_id: int,
    current_user: User = Depends(get_current_user()),
    db: Session = Depends(get_db)
):
    """Удаление поста"""
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.owner_id == current_user.id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Канал не найден"
        )
    
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.channel_id == channel_id
    ).first()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пост не найден"
        )
    
    # Удаляем из Telegram если пост был опубликован
    if post.status == "published":
        try:
            await telegram_service.delete_post(channel.channel_username, post.id)
        except Exception as e:
            pass  # Игнорируем ошибки удаления из Telegram
    
    # Удаляем медиа файл если есть
    if post.media_path and os.path.exists(post.media_path):
        os.remove(post.media_path)
    
    # Удаляем из базы данных
    db.delete(post)
    db.commit()
    
    return {"message": "Пост успешно удален"}

# AI endpoints
@app.post("/ai/generate-posts")
async def generate_posts(
    request: AIGenerationRequest,
    current_user: User = Depends(get_current_user()),
    db: Session = Depends(get_db)
):
    """Генерация постов с помощью ИИ"""
    channel = db.query(Channel).filter(
        Channel.id == request.channel_id,
        Channel.owner_id == current_user.id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Канал не найден"
        )
    
    if not channel.ai_provider or not channel.ai_model:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Для канала не настроен ИИ"
        )
    
    # Получаем недавние посты канала
    recent_posts = db.query(Post).filter(
        Post.channel_id == request.channel_id,
        Post.status == "published"
    ).order_by(Post.published_at.desc()).limit(10).all()
    
    recent_posts_text = [post.content for post in recent_posts]
    
    try:
        # Генерируем посты
        result = await ai_service.generate_posts(
            provider=channel.ai_provider,
            model=channel.ai_model,
            prompt=channel.ai_prompt,
            channel_description=channel.description or "",
            recent_posts=recent_posts_text,
            topic=request.topic,
            count=request.count
        )
        
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ошибка генерации постов: {str(e)}"
        )

@app.get("/ai/models/{provider}")
async def get_ai_models(provider: str):
    """Получение доступных моделей ИИ"""
    models = ai_service.get_available_models(provider)
    return {"models": models}

# AI Keys management
@app.post("/ai/keys", response_model=AIKeyResponse)
async def add_ai_key(
    ai_key: AIKeyCreate,
    request: Request,
    current_user: User = Depends(get_current_user("cookie")),
    db: Session = Depends(get_db)
):
    """Добавление API ключа ИИ"""
    db_key = AIKey(
        name=ai_key.name,
        provider=ai_key.service,  # для совместимости
        service=ai_key.service,
        api_key=ai_key.api_key,
        is_active=ai_key.is_active,
        owner_id=current_user.id
    )
    
    db.add(db_key)
    db.commit()
    db.refresh(db_key)
    
    # Скрываем ключ для ответа
    response_key = AIKeyResponse(
        id=db_key.id,
        name=db_key.name,
        provider=db_key.provider,
        service=db_key.service,
        api_key=db_key.api_key[:8] + "..." + db_key.api_key[-4:] if len(db_key.api_key) > 12 else db_key.api_key,
        is_active=db_key.is_active,
        created_at=db_key.created_at
    )
    
    return response_key

@app.get("/ai/keys", response_model=List[AIKeyResponse])
async def get_ai_keys(
    request: Request,
    current_user: User = Depends(get_current_user("cookie")),
    db: Session = Depends(get_db)
):
    """Получение API ключей пользователя"""
    keys = db.query(AIKey).filter(AIKey.owner_id == current_user.id).all()
    
    # Скрываем ключи для ответа
    response_keys = []
    for key in keys:
        response_keys.append(AIKeyResponse(
            id=key.id,
            name=key.name,
            provider=key.provider,
            service=key.service,
            api_key=key.api_key[:8] + "..." + key.api_key[-4:] if len(key.api_key) > 12 else key.api_key,
            is_active=key.is_active,
            created_at=key.created_at
        ))
    
    return response_keys

@app.put("/ai/keys/{key_id}", response_model=AIKeyResponse)
async def update_ai_key(
    key_id: int,
    key_update: AIKeyUpdate,
    request: Request,
    current_user: User = Depends(get_current_user("cookie")),
    db: Session = Depends(get_db)
):
    """Обновление API ключа ИИ"""
    db_key = db.query(AIKey).filter(
        AIKey.id == key_id,
        AIKey.owner_id == current_user.id
    ).first()
    
    if not db_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API ключ не найден"
        )
    
    # Обновляем поля
    for field, value in key_update.dict(exclude_unset=True).items():
        setattr(db_key, field, value)
    
    db.commit()
    db.refresh(db_key)
    
    # Скрываем ключ для ответа
    response_key = AIKeyResponse(
        id=db_key.id,
        name=db_key.name,
        provider=db_key.provider,
        service=db_key.service,
        api_key=db_key.api_key[:8] + "..." + db_key.api_key[-4:] if len(db_key.api_key) > 12 else db_key.api_key,
        is_active=db_key.is_active,
        created_at=db_key.created_at
    )
    
    return response_key

@app.delete("/ai/keys/{key_id}")
async def delete_ai_key(
    key_id: int,
    request: Request,
    current_user: User = Depends(get_current_user("cookie")),
    db: Session = Depends(get_db)
):
    """Удаление API ключа ИИ"""
    db_key = db.query(AIKey).filter(
        AIKey.id == key_id,
        AIKey.owner_id == current_user.id
    ).first()
    
    if not db_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API ключ не найден"
        )
    
    db.delete(db_key)
    db.commit()
    
    return {"message": "API ключ успешно удален"}

@app.post("/ai/keys/{key_id}/toggle")
async def toggle_ai_key(
    key_id: int,
    request: Request,
    current_user: User = Depends(get_current_user("cookie")),
    db: Session = Depends(get_db)
):
    """Переключение активности API ключа"""
    db_key = db.query(AIKey).filter(
        AIKey.id == key_id,
        AIKey.owner_id == current_user.id
    ).first()
    
    if not db_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API ключ не найден"
        )
    
    db_key.is_active = not db_key.is_active
    db.commit()
    db.refresh(db_key)
    
    # Скрываем ключ для ответа
    response_key = AIKeyResponse(
        id=db_key.id,
        name=db_key.name,
        provider=db_key.provider,
        service=db_key.service,
        api_key=db_key.api_key[:8] + "..." + db_key.api_key[-4:] if len(db_key.api_key) > 12 else db_key.api_key,
        is_active=db_key.is_active,
        created_at=db_key.created_at
    )
    
    return response_key

# Statistics endpoints
@app.get("/channels/{channel_id}/statistics")
async def get_channel_statistics(
    channel_id: int,
    current_user: User = Depends(get_current_user()),
    db: Session = Depends(get_db)
):
    """Получение статистики канала"""
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.owner_id == current_user.id
    ).first()
    
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Канал не найден"
        )
    
    try:
        # Получаем статистику через Telegram API
        stats = await telegram_service.get_channel_statistics(channel.channel_username)
        
        # Сохраняем в базу данных
        db_stats = ChannelStatistics(
            channel_id=channel_id,
            subscribers_count=stats["subscribers_count"],
            views_count=stats["total_views"],
            posts_count=stats["posts_count"],
            engagement_rate=stats["engagement_rate"]
        )
        
        db.add(db_stats)
        db.commit()
        
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ошибка получения статистики: {str(e)}"
        )

# Marketing endpoints
@app.get("/marketing/channels")
async def get_marketing_channels(
    current_user: User = Depends(get_current_user()),
    db: Session = Depends(get_db)
):
    """Получение каналов для рекламы"""
    user_channels = db.query(Channel).filter(Channel.owner_id == current_user.id).all()
    
    if not user_channels:
        return {"channels": {}}
    
    # Находим каналы для рекламы
    marketing_channels = await marketing_service.find_marketing_channels(user_channels)
    
    # Сохраняем в базу данных
    for channel_id, channels in marketing_channels.items():
        for channel_data in channels:
            db_marketing_channel = MarketingChannel(
                channel_username=channel_data.channel_username,
                channel_name=channel_data.channel_name,
                description=channel_data.description,
                subscribers_count=channel_data.subscribers_count,
                engagement_rate=channel_data.engagement_rate,
                category=channel_data.category,
                recommended_for_channel_id=channel_id,
                is_verified=channel_data.is_verified
            )
            db.add(db_marketing_channel)
    
    db.commit()
    
    return {"channels": marketing_channels}

# Web interface
@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Главная страница"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Telegram Bot Management</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .container { max-width: 800px; margin: 0 auto; }
            h1 { color: #333; }
            .feature { margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }
            .btn { background: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🤖 Telegram Bot Management Service</h1>
            <p>Сервис для автоведения Telegram каналов с ИИ поддержкой</p>
            
            <div class="feature">
                <h3>📊 Управление каналами</h3>
                <p>Добавляйте и управляйте своими Telegram каналами, отслеживайте статистику</p>
            </div>
            
            <div class="feature">
                <h3>🤖 ИИ генерация постов</h3>
                <p>Создавайте контент с помощью различных ИИ моделей</p>
            </div>
            
            <div class="feature">
                <h3>⏰ Отложенная публикация</h3>
                <p>Планируйте публикацию постов на определенное время</p>
            </div>
            
            <div class="feature">
                <h3>⏱️ Временные посты</h3>
                <p>Создавайте посты, которые автоматически удаляются через время</p>
            </div>
            
            <div class="feature">
                <h3>📈 Маркетинг</h3>
                <p>Находите подходящие каналы для рекламы</p>
            </div>
            
            <p><a href="/docs" class="btn">API Документация</a></p>
        </div>
    </body>
    </html>
    """

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
