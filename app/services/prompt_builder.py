from typing import List, Dict, Optional
from app.models import Device, PromptTemplate


def build_prompt(
    device: Device,
    template: Optional[PromptTemplate],
    history: List[Dict],
    current_message: str,
    device_nickname: str = "",
) -> Dict:
    if template:
        system_prompt = template.system_prompt
        context_count = template.context_messages_count
    else:
        system_prompt = "你是一个小红书用户，正在和别人私信聊天。回复简洁自然，不要暴露是AI。"
        context_count = 10

    system_prompt = system_prompt.replace("{name}", device_nickname or device.xhs_nickname or "我")

    recent = history[-context_count:] if len(history) > context_count else history

    context_lines = []
    for msg in recent:
        sender = "我" if msg["direction"] == "out" else (msg.get("sender_name") or "对方")
        context_lines.append(f"{sender}: {msg['content']}")

    context_text = "\n".join(context_lines) if context_lines else "（暂无历史消息）"

    user_prompt = (
        f"以下是最近的聊天记录：\n{context_text}\n\n"
        f"对方最新消息: {current_message}\n\n"
        f"请回复。只输出回复内容，不要加引号、前缀或解释。"
    )

    return {"system_prompt": system_prompt, "user_prompt": user_prompt}
