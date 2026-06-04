import asyncio
import logging
import random
import time
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Device, Conversation, Message, OperationLog, _now
from app.config import get_config
from app.services.adb_executor import adb_executor
from app.services.diff_engine import find_new_messages
from app.services.llm_service import LLMService
from app.services.prompt_builder import build_prompt

logger = logging.getLogger(__name__)


class Collector:
    def __init__(self):
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._daily_reply_counts = {}
        self._last_reply_time = {}
        self._rest_until = {}

    async def start(self):
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._run_loop())
        logger.info("采集器已启动")

    async def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()
            self._task = None
        logger.info("采集器已停止")

    async def _run_loop(self):
        while self._running:
            try:
                cfg = get_config()
                now = datetime.now()
                if cfg.anti_risk.active_hours_start <= now.hour < cfg.anti_risk.active_hours_end:
                    await self._scan_all_devices()
                else:
                    logger.debug(f"非活跃时段 ({now.hour}:00)，跳过采集")
                await asyncio.sleep(cfg.collector.default_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"采集循环异常: {e}")
                await asyncio.sleep(30)

    async def _scan_all_devices(self):
        db = SessionLocal()
        try:
            devices = db.query(Device).filter(Device.status == "active").all()
            cfg = get_config()
            if cfg.anti_risk.shuffle_processing_order:
                random.shuffle(devices)
            for device in devices:
                await self._scan_device(db, device)
        finally:
            db.close()

    async def _scan_device(self, db: Session, device: Device):
        try:
            if self._is_resting(device.id):
                return

            dm_list = adb_executor.get_dm_list(device.phone_ip, device.adb_port)

            dm_list.sort(key=lambda x: x.get("unread", 0), reverse=True)

            for dm in dm_list:
                conv = self._get_or_create_conversation(db, device, dm)
                unread = dm.get("unread", 0)
                conv.unread_count = unread

                if unread > 0:
                    messages = adb_executor.get_chat_messages(device.phone_ip, device.adb_port, dm["name"])
                    new_msgs = find_new_messages(db, conv.id, messages)

                    for msg in new_msgs:
                        self._save_message(db, conv, msg)
                        cfg = get_config()
                        if cfg.auto_reply.enabled and device.auto_reply_enabled:
                            if self._can_auto_reply(device.id, cfg):
                                await self._auto_reply(db, device, conv, msg["content"])

            device.last_scan_at = _now()
            db.commit()
        except Exception as e:
            logger.error(f"扫描设备 {device.name} 失败: {e}")
            self._log_action(db, "error", device.id, None, str(e))

    def _get_or_create_conversation(self, db: Session, device: Device, dm: dict) -> Conversation:
        conv = (
            db.query(Conversation)
            .filter(
                Conversation.device_id == device.id,
                Conversation.target_nickname == dm["name"],
                Conversation.conversation_type == "dm",
            )
            .first()
        )
        if not conv:
            conv = Conversation(
                device_id=device.id,
                target_user_id=dm["name"],
                target_nickname=dm["name"],
                conversation_type="dm",
                created_at=_now(),
            )
            db.add(conv)
            db.flush()
        return conv

    def _save_message(self, db: Session, conv: Conversation, msg: dict):
        db_msg = Message(
            conversation_id=conv.id,
            direction="in",
            content=msg["content"],
            sender_name=msg.get("sender", "unknown"),
            status="received",
            created_at=_now(),
        )
        db.add(db_msg)
        conv.last_message_at = _now()
        conv.last_message_preview = msg["content"][:100]

    async def _auto_reply(self, db: Session, device: Device, conv: Conversation, incoming_message: str):
        try:
            cfg = get_config()
            template = device.prompt_template
            history = (
                db.query(Message)
                .filter(Message.conversation_id == conv.id)
                .order_by(Message.created_at.desc())
                .limit(template.context_messages_count if template else 10)
                .all()
            )
            history.reverse()
            history_dicts = [{"direction": m.direction, "content": m.content, "sender_name": m.sender_name} for m in history]

            prompt = build_prompt(device, template, history_dicts, incoming_message, device.xhs_nickname or "")

            llm_service = LLMService(db)
            result = await llm_service.generate_reply(prompt["system_prompt"], history_dicts, prompt["user_prompt"])

            if not result:
                self._log_action(db, "ai_generate_failed", device.id, conv.id, "所有 LLM 调用失败")
                return

            reply_text = result["text"]

            from app.services.diff_engine import check_content_similarity
            is_similar, similarity = check_content_similarity(db, reply_text)
            if is_similar:
                reply_text = await self._rewrite_reply(db, llm_service, prompt, reply_text)

            delay = cfg.anti_risk.reply_interval_base + random.uniform(0, cfg.anti_risk.reply_interval_random)
            logger.info(f"等待 {delay:.0f} 秒后回复 {conv.target_nickname}")
            await asyncio.sleep(delay)

            read_delay = random.uniform(cfg.anti_risk.read_delay_min, cfg.anti_risk.read_delay_max)
            await asyncio.sleep(read_delay)

            success = await adb_executor.send_message(
                device.phone_ip,
                device.adb_port,
                conv.target_nickname,
                reply_text,
                typing_delay=cfg.anti_risk.typing_delay_per_char,
                typing_random=cfg.anti_risk.typing_delay_random,
                click_offset=cfg.anti_risk.click_offset_pixels,
            )

            if success:
                out_msg = Message(
                    conversation_id=conv.id,
                    direction="out",
                    content=reply_text,
                    sender_name="我",
                    is_ai_generated=True,
                    ai_model=result["model"],
                    status="sent",
                    created_at=_now(),
                    sent_at=_now(),
                )
                db.add(out_msg)
                conv.last_message_at = _now()
                conv.last_message_preview = reply_text[:100]

                self._daily_reply_counts[device.id] = self._daily_reply_counts.get(device.id, 0) + 1
                self._last_reply_time[device.id] = time.time()

                self._log_action(db, "ai_reply", device.id, conv.id, f"AI回复成功: {reply_text[:50]}")
            else:
                self._log_action(db, "send_failed", device.id, conv.id, "ADB发送失败")

            db.commit()
        except Exception as e:
            logger.error(f"自动回复失败: {e}")
            self._log_action(db, "ai_reply_error", device.id, conv.id, str(e))

    async def _rewrite_reply(self, db: Session, llm_service: LLMService, prompt: dict, original: str) -> str:
        rewrite_prompt = f"请用不同的表达方式重新回复以下内容，保持意思不变但措辞完全不同：\n{original}"
        result = await llm_service.generate_reply(prompt["system_prompt"], [], rewrite_prompt)
        return result["text"] if result else original

    def _can_auto_reply(self, device_id: int, cfg) -> bool:
        today_count = self._daily_reply_counts.get(device_id, 0)
        if today_count >= cfg.anti_risk.daily_reply_limit:
            return False

        if cfg.anti_risk.warmup_enabled:
            warmup_limits = cfg.anti_risk.warmup_daily_limits
            if warmup_limits and today_count >= warmup_limits[min(len(warmup_limits) - 1, 0)]:
                return False

        last_time = self._last_reply_time.get(device_id, 0)
        if cfg.anti_risk.throttle_threshold and today_count >= cfg.anti_risk.throttle_threshold:
            min_interval = cfg.anti_risk.throttle_interval_base
        else:
            min_interval = cfg.anti_risk.reply_interval_base

        if time.time() - last_time < min_interval:
            return False

        if today_count > 0 and today_count % cfg.anti_risk.rest_after_replies == 0:
            rest_duration = random.uniform(cfg.anti_risk.rest_duration_min, cfg.anti_risk.rest_duration_max)
            self._rest_until[device_id] = time.time() + rest_duration
            logger.info(f"设备 {device_id} 进入休息，{rest_duration:.0f} 秒后恢复")

        return True

    def _is_resting(self, device_id: int) -> bool:
        until = self._rest_until.get(device_id, 0)
        if time.time() < until:
            return True
        self._rest_until.pop(device_id, None)
        return False

    def _log_action(self, db: Session, action: str, device_id: int, conversation_id: Optional[int], message: str):
        log = OperationLog(
            action=action,
            device_id=device_id,
            conversation_id=conversation_id,
            message=message,
            created_at=_now(),
        )
        db.add(log)

    def reset_daily_counts(self):
        self._daily_reply_counts.clear()


collector = Collector()
