import difflib
from typing import List, Dict, Tuple
from sqlalchemy.orm import Session
from app.models import Message


def find_new_messages(db: Session, conversation_id: int, scanned_messages: List[Dict]) -> List[Dict]:
    if not scanned_messages:
        return []

    existing = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(20)
        .all()
    )
    existing_contents = {m.content for m in existing}

    new_messages = []
    for msg in scanned_messages:
        content = msg.get("content", "").strip()
        if not content:
            continue
        if content not in existing_contents:
            if not _is_similar_to_existing(content, existing_contents):
                new_messages.append(msg)

    return new_messages


def _is_similar_to_existing(content: str, existing: set, threshold: float = 0.85) -> bool:
    for exist in existing:
        ratio = difflib.SequenceMatcher(None, content, exist).ratio()
        if ratio > threshold:
            return True
    return False


def check_content_similarity(db: Session, new_content: str, recent_count: int = 50) -> Tuple[bool, float]:
    recent = (
        db.query(Message)
        .filter(Message.direction == "out")
        .order_by(Message.created_at.desc())
        .limit(recent_count)
        .all()
    )

    max_similarity = 0.0
    for msg in recent:
        ratio = difflib.SequenceMatcher(None, new_content, msg.content).ratio()
        max_similarity = max(max_similarity, ratio)

    return max_similarity > 0.8, max_similarity
