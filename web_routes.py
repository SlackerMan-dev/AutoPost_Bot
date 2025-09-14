from fastapi import APIRouter, Depends, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import os

from database import get_db, User, Channel, Post, AIKey, MarketingChannel
from auth import get_current_user
from ai_service import AIService
from telegram_service import TelegramService
from marketing_service import MarketingService

router = APIRouter()
templates = Jinja2Templates(directory="templates")

ai_service = AIService()
telegram_service = TelegramService()
marketing_service = MarketingService()

# Главная страница
@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

# Дашборд
@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, current_user: User = Depends(get_current_user("cookie"))):
    return templates.TemplateResponse("dashboard.html", {"request": request})

# Страница каналов
@router.get("/web/channels", response_class=HTMLResponse)
async def channels_page(
    request: Request,
    current_user: User = Depends(get_current_user("cookie")),
    db: Session = Depends(get_db),
):
    channels = db.query(Channel).filter(Channel.owner_id == current_user.id).all()
    return templates.TemplateResponse("channels.html", {
        "request": request,
        "channels": channels
    })

# Страница постов
@router.get("/web/posts", response_class=HTMLResponse)
async def posts_page(
    request: Request,
    current_user: User = Depends(get_current_user("cookie")),
    db: Session = Depends(get_db),
):
    channels = db.query(Channel).filter(Channel.owner_id == current_user.id).all()
    return templates.TemplateResponse("posts.html", {
        "request": request,
        "channels": channels
    })

# Страница ИИ генерации
@router.get("/web/ai", response_class=HTMLResponse)
async def ai_page(
    request: Request,
    current_user: User = Depends(get_current_user("cookie")),
    db: Session = Depends(get_db),
):
    channels = db.query(Channel).filter(Channel.owner_id == current_user.id).all()
    ai_keys = db.query(AIKey).filter(AIKey.owner_id == current_user.id).all()
    return templates.TemplateResponse("ai.html", {
        "request": request,
        "channels": channels,
        "ai_keys": ai_keys
    })

# Страница маркетинга
@router.get("/web/marketing", response_class=HTMLResponse)
async def marketing_page(
    request: Request,
    current_user: User = Depends(get_current_user("cookie")),
    db: Session = Depends(get_db),
):
    channels = db.query(Channel).filter(Channel.owner_id == current_user.id).all()
    marketing_channels = db.query(MarketingChannel).all()
    return templates.TemplateResponse("marketing.html", {
        "request": request,
        "channels": channels,
        "marketing_channels": marketing_channels
    })

# Страница настроек
@router.get("/web/settings", response_class=HTMLResponse)
async def settings_page(
    request: Request,
    current_user: User = Depends(get_current_user("cookie")),
    db: Session = Depends(get_db),
):
    ai_keys = db.query(AIKey).filter(AIKey.owner_id == current_user.id).all()
    return templates.TemplateResponse("settings.html", {
        "request": request,
        "ai_keys": ai_keys
    })

# Выход
@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/")
    response.delete_cookie("access_token")
    return response

