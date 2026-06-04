from pydantic import BaseModel
from typing import Optional, List


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    token: str
    user: dict


class DeviceCreate(BaseModel):
    name: str
    phone_ip: str
    adb_port: int = 5555
    xhs_nickname: Optional[str] = None
    xhs_user_id: Optional[str] = None
    auto_reply_enabled: bool = True
    review_required: bool = False
    collect_interval: int = 60
    prompt_template_id: Optional[int] = None


class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    phone_ip: Optional[str] = None
    adb_port: Optional[int] = None
    xhs_nickname: Optional[str] = None
    xhs_user_id: Optional[str] = None
    auto_reply_enabled: Optional[bool] = None
    review_required: Optional[bool] = None
    collect_interval: Optional[int] = None
    prompt_template_id: Optional[int] = None
    status: Optional[str] = None


class ConversationReply(BaseModel):
    content: str


class LLMProviderCreate(BaseModel):
    name: str
    provider_type: str
    api_key: str
    api_base_url: Optional[str] = None
    model_name: str
    priority: int = 0
    max_tokens: int = 500
    temperature: float = 0.7
    is_enabled: bool = True


class LLMProviderUpdate(BaseModel):
    name: Optional[str] = None
    provider_type: Optional[str] = None
    api_key: Optional[str] = None
    api_base_url: Optional[str] = None
    model_name: Optional[str] = None
    priority: Optional[int] = None
    max_tokens: Optional[int] = None
    temperature: Optional[float] = None
    is_enabled: Optional[bool] = None


class PromptTemplateCreate(BaseModel):
    name: str
    description: Optional[str] = None
    system_prompt: str
    context_messages_count: int = 10
    is_default: bool = False
    category: str = "general"


class PromptTemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    context_messages_count: Optional[int] = None
    is_default: Optional[bool] = None
    category: Optional[str] = None


class SystemSettingsUpdate(BaseModel):
    settings: dict


class AutoReplyConfigUpdate(BaseModel):
    enabled: Optional[bool] = None
    default_context_messages: Optional[int] = None


class AntiRiskConfigUpdate(BaseModel):
    reply_interval_base: Optional[int] = None
    reply_interval_random: Optional[int] = None
    daily_reply_limit: Optional[int] = None
    throttle_threshold: Optional[int] = None
    throttle_interval_base: Optional[int] = None
    throttle_interval_random: Optional[int] = None
    read_delay_min: Optional[int] = None
    read_delay_max: Optional[int] = None
    typing_delay_per_char: Optional[float] = None
    typing_delay_random: Optional[float] = None
    active_hours_start: Optional[int] = None
    active_hours_end: Optional[int] = None
    rest_after_replies: Optional[int] = None
    rest_duration_min: Optional[int] = None
    rest_duration_max: Optional[int] = None
    content_similarity_threshold: Optional[float] = None
    browse_between_replies: Optional[bool] = None
    click_offset_pixels: Optional[int] = None
    shuffle_processing_order: Optional[bool] = None
    warmup_enabled: Optional[bool] = None
    warmup_days: Optional[int] = None
