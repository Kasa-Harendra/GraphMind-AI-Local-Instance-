"""
Settings API — GET/PUT for platform-wide LLM provider configuration.
Settings are persisted directly to the .env file and managed centrally via app/core/config.py.
"""
from typing import Optional
import os
from pathlib import Path

from fastapi import APIRouter
from dotenv import set_key

from app.core.config import settings, Settings

router = APIRouter()

ENV_FILE = Path(__file__).parent.parent.parent / ".env"

@router.get("", response_model=Settings)
async def get_settings():
    """Return current platform settings (API key is masked)."""
    # Create a copy to mask keys
    result = settings.model_copy()
    
    # Mask the API key
    if result.api_key:
        result.api_key = "•" * 8 + result.api_key[-4:] if len(result.api_key) > 4 else "••••"
    if result.chat_api_key:
        result.chat_api_key = "•" * 8 + result.chat_api_key[-4:] if len(result.chat_api_key) > 4 else "••••"
        
    return result


@router.put("", response_model=Settings)
async def save_settings(body: Settings):
    """Persist updated settings to .env and update in-memory config."""
    new_data = body.model_dump()

    # If user submitted a masked key, keep the existing one
    if new_data.get("api_key") and new_data["api_key"].startswith("•"):
        new_data["api_key"] = settings.api_key
        
    if new_data.get("chat_api_key") and new_data["chat_api_key"].startswith("•"):
        new_data["chat_api_key"] = settings.chat_api_key

    # Update the in-memory settings object directly
    for k, v in new_data.items():
        setattr(settings, k, v)
        
        # Persist to .env file
        if v is not None:
            # pydantic-settings uses uppercase for env vars by default, but let's write exactly the key the frontend expects
            set_key(str(ENV_FILE), k.upper(), str(v))
        else:
            # If value is None, we could remove the key or leave it empty
            set_key(str(ENV_FILE), k.upper(), "")

    # Return the updated masked settings
    result = settings.model_copy()
    if result.api_key:
        result.api_key = "•" * 8 + result.api_key[-4:] if len(result.api_key) > 4 else "••••"
    if result.chat_api_key:
        result.chat_api_key = "•" * 8 + result.chat_api_key[-4:] if len(result.chat_api_key) > 4 else "••••"
        
    return result
