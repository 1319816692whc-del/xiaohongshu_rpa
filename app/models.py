import time
from sqlalchemy import Column, Integer, String, Boolean, Float, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


def _now():
    return int(time.time())


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(64), nullable=False)
    phone_ip = Column(String(18), nullable=False, unique=True)
    adb_port = Column(Integer, default=5555)
    xhs_nickname = Column(String(64))
    xhs_user_id = Column(String(64))
    auto_reply_enabled = Column(Boolean, default=True)
    review_required = Column(Boolean, default=False)
    collect_interval = Column(Integer, default=60)
    prompt_template_id = Column(Integer, ForeignKey("prompt_templates.id"), nullable=True)
    status = Column(String(16), default="active")
    last_scan_at = Column(Integer, default=0)
    created_at = Column(Integer, default=_now)
    updated_at = Column(Integer, default=_now, onupdate=_now)

    conversations = relationship("Conversation", back_populates="device", cascade="all, delete-orphan")
    prompt_template = relationship("PromptTemplate", foreign_keys=[prompt_template_id])


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    target_user_id = Column(String(64), nullable=False)
    target_nickname = Column(String(64))
    target_avatar = Column(String(256))
    conversation_type = Column(String(16), default="dm")
    source_id = Column(String(64))
    last_message_at = Column(Integer, default=0)
    last_message_preview = Column(String(256))
    unread_count = Column(Integer, default=0)
    ai_reply_enabled = Column(Boolean, nullable=True)
    created_at = Column(Integer, default=_now)
    updated_at = Column(Integer, default=_now, onupdate=_now)

    device = relationship("Device", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    direction = Column(String(4), nullable=False)
    content = Column(Text, nullable=False)
    sender_name = Column(String(64))
    is_ai_generated = Column(Boolean, default=False)
    ai_model = Column(String(64))
    ai_prompt_used = Column(Text)
    status = Column(String(16), default="sent")
    xhs_message_raw = Column(Text)
    created_at = Column(Integer, default=_now)
    sent_at = Column(Integer)

    conversation = relationship("Conversation", back_populates="messages")


class LLMProvider(Base):
    __tablename__ = "llm_providers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(64), nullable=False)
    provider_type = Column(String(32), nullable=False)
    api_key = Column(String(256), nullable=False)
    api_base_url = Column(String(256))
    model_name = Column(String(64), nullable=False)
    priority = Column(Integer, default=0)
    max_tokens = Column(Integer, default=500)
    temperature = Column(Float, default=0.7)
    is_enabled = Column(Boolean, default=True)
    total_calls = Column(Integer, default=0)
    total_errors = Column(Integer, default=0)
    last_used_at = Column(Integer)
    created_at = Column(Integer, default=_now)


class PromptTemplate(Base):
    __tablename__ = "prompt_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(64), nullable=False)
    description = Column(String(256))
    system_prompt = Column(Text, nullable=False)
    context_messages_count = Column(Integer, default=10)
    is_default = Column(Boolean, default=False)
    category = Column(String(32), default="general")
    created_at = Column(Integer, default=_now)
    updated_at = Column(Integer, default=_now, onupdate=_now)


class SystemSetting(Base):
    __tablename__ = "system_settings"

    key = Column(String(64), primary_key=True)
    value = Column(Text, nullable=False)
    description = Column(String(256))
    updated_at = Column(Integer, default=_now, onupdate=_now)


class OperationLog(Base):
    __tablename__ = "operation_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    action = Column(String(32), nullable=False)
    device_id = Column(Integer)
    conversation_id = Column(Integer)
    message = Column(Text)
    details = Column(Text)
    created_at = Column(Integer, default=_now)
