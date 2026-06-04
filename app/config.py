import yaml
from pathlib import Path
from pydantic import BaseModel
from typing import Optional

class ServerConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8080
    debug: bool = False

class DatabaseConfig(BaseModel):
    path: str = "./data/xhs_rpa.db"

class JWTConfig(BaseModel):
    secret: str = "CHANGE_ME_TO_A_RANDOM_SECRET"
    expire_hours: int = 72

class AdminConfig(BaseModel):
    username: str = "sysadmin"
    password: str = "changeme"

class CollectorConfig(BaseModel):
    enabled: bool = True
    default_interval: int = 60
    notification_scan_interval: int = 15

class AntiRiskConfig(BaseModel):
    reply_interval_base: int = 30
    reply_interval_random: int = 90
    daily_reply_limit: int = 50
    throttle_threshold: int = 40
    throttle_interval_base: int = 120
    throttle_interval_random: int = 180
    read_delay_min: int = 2
    read_delay_max: int = 10
    typing_delay_per_char: float = 0.1
    typing_delay_random: float = 0.05
    active_hours_start: int = 8
    active_hours_end: int = 23
    rest_after_replies: int = 10
    rest_duration_min: int = 600
    rest_duration_max: int = 1800
    content_similarity_threshold: float = 0.8
    browse_between_replies: bool = True
    click_offset_pixels: int = 5
    shuffle_processing_order: bool = True
    warmup_enabled: bool = True
    warmup_days: int = 3
    warmup_daily_limits: list = [10, 20, 50]

class AutoReplyConfig(BaseModel):
    enabled: bool = False
    default_context_messages: int = 10

class LogConfig(BaseModel):
    level: str = "INFO"
    file: str = "./data/xhs_rpa.log"

class AppConfig(BaseModel):
    server: ServerConfig = ServerConfig()
    database: DatabaseConfig = DatabaseConfig()
    jwt: JWTConfig = JWTConfig()
    admin: AdminConfig = AdminConfig()
    collector: CollectorConfig = CollectorConfig()
    anti_risk: AntiRiskConfig = AntiRiskConfig()
    auto_reply: AutoReplyConfig = AutoReplyConfig()
    log: LogConfig = LogConfig()

config: Optional[AppConfig] = None

def load_config(path: str = "config.yaml") -> AppConfig:
    global config
    config_path = Path(path)
    if config_path.exists():
        with open(config_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        config = AppConfig(**data)
    else:
        config = AppConfig()
    return config

def get_config() -> AppConfig:
    global config
    if config is None:
        load_config()
    return config
