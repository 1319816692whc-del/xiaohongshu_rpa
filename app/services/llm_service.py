import httpx
import json
import logging
import time
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models import LLMProvider, _now

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self, db: Session):
        self.db = db

    def get_enabled_providers(self) -> List[LLMProvider]:
        return (
            self.db.query(LLMProvider)
            .filter(LLMProvider.is_enabled == True)
            .order_by(LLMProvider.priority)
            .all()
        )

    async def generate_reply(self, system_prompt: str, messages: List[Dict[str, str]], user_message: str) -> Optional[Dict[str, Any]]:
        providers = self.get_enabled_providers()
        if not providers:
            logger.error("没有可用的 LLM 提供商")
            return None

        for provider in providers:
            try:
                result = await self._call_provider(provider, system_prompt, messages, user_message)
                provider.total_calls += 1
                provider.last_used_at = _now()
                self.db.commit()
                return {"text": result, "model": provider.model_name, "provider_id": provider.id}
            except Exception as e:
                provider.total_errors += 1
                self.db.commit()
                logger.warning(f"LLM 提供商 {provider.name} 调用失败: {e}")
                continue

        logger.error("所有 LLM 提供商均调用失败")
        return None

    async def _call_provider(self, provider: LLMProvider, system_prompt: str, messages: List[Dict[str, str]], user_message: str) -> str:
        api_messages = [{"role": "system", "content": system_prompt}]
        for msg in messages:
            role = "assistant" if msg["direction"] == "out" else "user"
            api_messages.append({"role": role, "content": msg["content"]})
        api_messages.append({"role": "user", "content": user_message})

        if provider.provider_type in ("openai", "custom"):
            return await self._call_openai_compatible(provider, api_messages)
        elif provider.provider_type == "claude":
            return await self._call_claude(provider, api_messages)
        elif provider.provider_type == "qwen":
            return await self._call_qwen(provider, api_messages)
        else:
            return await self._call_openai_compatible(provider, api_messages)

    async def _call_openai_compatible(self, provider: LLMProvider, messages: List[Dict]) -> str:
        base_url = provider.api_base_url or "https://api.openai.com/v1"
        url = f"{base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {provider.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": provider.model_name,
            "messages": messages,
            "max_tokens": provider.max_tokens,
            "temperature": provider.temperature,
        }
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()

    async def _call_claude(self, provider: LLMProvider, messages: List[Dict]) -> str:
        base_url = provider.api_base_url or "https://api.anthropic.com"
        url = f"{base_url.rstrip('/')}/v1/messages"
        system_msg = ""
        api_messages = []
        for msg in messages:
            if msg["role"] == "system":
                system_msg = msg["content"]
            else:
                api_messages.append(msg)
        headers = {"x-api-key": provider.api_key, "anthropic-version": "2023-06-01", "Content-Type": "application/json"}
        payload = {
            "model": provider.model_name,
            "max_tokens": provider.max_tokens,
            "temperature": provider.temperature,
            "system": system_msg,
            "messages": api_messages,
        }
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            return data["content"][0]["text"].strip()

    async def _call_qwen(self, provider: LLMProvider, messages: List[Dict]) -> str:
        base_url = provider.api_base_url or "https://dashscope.aliyuncs.com/compatible-mode/v1"
        url = f"{base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {provider.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": provider.model_name,
            "messages": messages,
            "max_tokens": provider.max_tokens,
            "temperature": provider.temperature,
        }
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()

    async def test_provider(self, provider: LLMProvider) -> Dict[str, Any]:
        try:
            result = await self._call_provider(
                provider,
                "你是一个助手。",
                [],
                "你好，请回复OK",
            )
            return {"success": True, "message": f"测试成功: {result[:50]}"}
        except Exception as e:
            return {"success": False, "message": f"测试失败: {str(e)}"}
