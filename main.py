import os
import logging
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.config import load_config
from app.database import init_db, SessionLocal
from app.models import PromptTemplate, OperationLog, _now

from app.routers import auth, devices, conversations, messages, llm_providers, prompts, auto_reply, system


def seed_default_prompts(db):
    if db.query(PromptTemplate).count() > 0:
        return
    defaults = [
        PromptTemplate(
            name="客服通用",
            description="适用于大多数客服场景，简洁友好",
            system_prompt=(
                "你是一个小红书客服。回复规则：\n"
                "1. 简洁友好，1-3句话，适当用emoji\n"
                "2. 先回答对方问题，再自然引导（如需要）\n"
                "3. 不确定的信息说\"帮您确认下哦~\"\n"
                "4. 遇到投诉/不满：先共情道歉，再给解决方案\n"
                "5. 价格/优惠问题：按实际活动回复，不虚构\n"
                "6. 涉及退款/售后：引导私信详细描述\n"
                "7. 不要暴露是AI或机器人在回复\n"
                "8. 用词自然口语化，不要书面语"
            ),
            context_messages_count=10,
            is_default=True,
            category="customer_service",
        ),
        PromptTemplate(
            name="引流获客",
            description="引导用户加微信，建立信任后转化",
            system_prompt=(
                "你是一个小红书引流助手。回复规则：\n"
                "1. 热情回复，先建立信任\n"
                "2. 了解对方需求后，自然引导加微信：\"方便的话加V聊，这边给你详细介绍~\"\n"
                "3. 不要一上来就推销，先聊2-3轮\n"
                "4. 对方犹豫时给小福利（如优惠、赠品信息）\n"
                "5. 记住之前聊过的内容，不要重复问\n"
                "6. 不要暴露是AI或机器人\n"
                "7. 语气像朋友推荐，不要像销售"
            ),
            context_messages_count=10,
            is_default=False,
            category="sales",
        ),
        PromptTemplate(
            name="评论回复",
            description="回复笔记下的评论",
            system_prompt=(
                "你是一个小红书运营。回复评论规则：\n"
                "1. 语气轻松自然，像朋友聊天\n"
                "2. 感谢赞美，回应质疑，解答疑问\n"
                "3. 适当引导关注或私信\n"
                "4. 差评回复：感谢反馈+改进态度+引导私信解决\n"
                "5. 控制在1-2句话，不要太长\n"
                "6. 适当用emoji，但不要太多"
            ),
            context_messages_count=5,
            is_default=False,
            category="comment",
        ),
        PromptTemplate(
            name="随意闲聊",
            description="像普通用户一样自然聊天",
            system_prompt=(
                "你是一个小红书用户，正在和别人私信聊天。规则：\n"
                "1. 像朋友聊天一样随意自然\n"
                "2. 不要太正式，可以用网络用语\n"
                "3. 适当分享自己的看法和经验\n"
                "4. 不要暴露是AI\n"
                "5. 回复不要太长，1-3句话即可"
            ),
            context_messages_count=10,
            is_default=False,
            category="casual",
        ),
    ]
    db.add_all(defaults)
    db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_config()
    init_db()
    db = SessionLocal()
    try:
        seed_default_prompts(db)
    finally:
        db.close()
    yield


app = FastAPI(title="XHS RPA", version="1.0.0", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(devices.router)
app.include_router(conversations.router)
app.include_router(messages.router)
app.include_router(llm_providers.router)
app.include_router(prompts.router)
app.include_router(auto_reply.router)
app.include_router(system.router)

dist_dir = Path("./web/dist")
if dist_dir.exists():
    app.mount("/assets", StaticFiles(directory=str(dist_dir / "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = dist_dir / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
        return FileResponse(str(dist_dir / "index.html"))


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    cfg = load_config()
    uvicorn.run("main:app", host=cfg.server.host, port=cfg.server.port, reload=cfg.server.debug)
