"""
AI Assistant Routes — Multi-model personal cybersecurity assistant.
Supports: single chat, council mode, debate mode, mentor mode.
"""

import json
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database import get_db
from app.models.models import (
    User, Conversation, ConversationMessage,
    UserSkill, CTFSubmission,
)
from app.routes.auth import get_current_user
from app.services.ai.assistant import CyberShishyaAssistant, AssistantMode

router = APIRouter(prefix="/assistant", tags=["ai-assistant"])
limiter = Limiter(key_func=get_remote_address)

# Singleton assistant instance
_assistant = CyberShishyaAssistant()


# ── Schemas ──────────────────────────────────────────────────────────────────


class ChatRequest(BaseModel):
    message: str
    mode: str = "single"  # single, council, debate, mentor
    conversation_id: Optional[int] = None
    preferred_model: Optional[str] = None  # openai, claude, gemini, groq, mistral


class ChatResponse(BaseModel):
    conversation_id: int
    response: str
    mode: str
    provider: Optional[str] = None
    provider_name: Optional[str] = None
    model: Optional[str] = None
    icon: Optional[str] = None
    latency: Optional[float] = None
    routed_to: Optional[str] = None
    council_responses: Optional[list] = None
    round1: Optional[list] = None
    round2: Optional[list] = None
    verdict: Optional[str] = None


class ConversationListItem(BaseModel):
    id: int
    title: str
    mode: str
    created_at: datetime
    updated_at: datetime
    message_count: int

    class Config:
        from_attributes = True


class ConversationDetail(BaseModel):
    id: int
    title: str
    mode: str
    created_at: datetime
    messages: list

    class Config:
        from_attributes = True


# ── Helpers ──────────────────────────────────────────────────────────────────


def _get_user_context(user: User, db: Session) -> dict:
    """Build user context for mentor mode."""
    skills = db.query(UserSkill).filter(UserSkill.user_id == user.id).all()
    skill_map = {s.category: s.score for s in skills}
    solved = db.query(CTFSubmission).filter(
        CTFSubmission.user_id == user.id,
        CTFSubmission.is_correct == True,
    ).count()

    return {
        "rank": user.rank,
        "xp": user.xp,
        "skills": skill_map,
        "challenges_solved": solved,
        "streak": user.streak_days,
    }


def _get_conversation_history(conversation: Conversation, limit: int = 10) -> list:
    """Get recent messages from a conversation."""
    recent = sorted(conversation.messages, key=lambda m: m.created_at)[-limit:]
    return [
        {"role": m.role, "content": m.content}
        for m in recent
    ]


def _auto_title(message: str) -> str:
    """Generate a title from the first message."""
    clean = message.strip().replace("\n", " ")
    if len(clean) > 60:
        return clean[:57] + "..."
    return clean


# ── Endpoints ────────────────────────────────────────────────────────────────


@router.get("/status")
def assistant_status():
    """Get status of all AI council members."""
    return _assistant.get_status()


@router.post("/chat", response_model=ChatResponse)
@limiter.limit("30/minute")
async def chat(
    req: ChatRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Send a message to the AI assistant."""
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    # Validate mode
    try:
        mode = AssistantMode(req.mode)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid mode: {req.mode}. Use: single, council, debate, mentor")

    # Get or create conversation
    conversation = None
    if req.conversation_id:
        conversation = db.query(Conversation).filter(
            Conversation.id == req.conversation_id,
            Conversation.user_id == current_user.id,
        ).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")

    if not conversation:
        conversation = Conversation(
            user_id=current_user.id,
            title=_auto_title(req.message),
            mode=req.mode,
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    # Save user message
    user_msg = ConversationMessage(
        conversation_id=conversation.id,
        role="user",
        content=req.message,
        mode=req.mode,
    )
    db.add(user_msg)
    db.commit()

    # Build context
    conversation_history = _get_conversation_history(conversation)
    user_context = _get_user_context(current_user, db) if mode == AssistantMode.MENTOR else None

    # Call assistant
    result = await _assistant.chat(
        message=req.message,
        mode=mode,
        conversation_history=conversation_history,
        preferred_model=req.preferred_model,
        user_context=user_context,
    )

    # Extract response text based on mode
    if mode in (AssistantMode.SINGLE, AssistantMode.MENTOR):
        response_text = result.get("response", "")
        provider = result.get("provider")
        provider_name = result.get("name")
        model = result.get("model")
        icon = result.get("icon")
        latency = result.get("latency")
        routed_to = result.get("routed_to")
        council_responses = None
        round1 = None
        round2 = None
        verdict = None

    elif mode == AssistantMode.COUNCIL:
        response_text = result.get("synthesized_response", "")
        provider = None
        provider_name = result.get("synthesized_by")
        model = None
        icon = None
        latency = result.get("total_latency")
        routed_to = None
        council_responses = result.get("council_responses", [])
        round1 = None
        round2 = None
        verdict = None

    elif mode == AssistantMode.DEBATE:
        response_text = result.get("verdict", "")
        provider = None
        provider_name = result.get("moderated_by")
        model = None
        icon = None
        latency = None
        routed_to = None
        council_responses = None
        round1 = result.get("round1", [])
        round2 = result.get("round2", [])
        verdict = result.get("verdict")

    else:
        response_text = str(result)
        provider = provider_name = model = icon = latency = routed_to = None
        council_responses = round1 = round2 = verdict = None

    # Save assistant response
    metadata = {
        k: v for k, v in {
            "latency": latency,
            "routed_to": routed_to,
            "council_count": len(council_responses) if council_responses else None,
        }.items() if v is not None
    }

    assistant_msg = ConversationMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=response_text,
        provider=provider,
        provider_name=provider_name,
        mode=req.mode,
        metadata_json=json.dumps(metadata) if metadata else None,
    )
    db.add(assistant_msg)

    # Update conversation timestamp
    conversation.updated_at = datetime.utcnow()
    db.commit()

    return ChatResponse(
        conversation_id=conversation.id,
        response=response_text,
        mode=req.mode,
        provider=provider,
        provider_name=provider_name,
        model=model,
        icon=icon,
        latency=latency,
        routed_to=routed_to,
        council_responses=council_responses,
        round1=round1,
        round2=round2,
        verdict=verdict,
    )


@router.get("/conversations")
def list_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all conversations for the current user."""
    convos = (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.updated_at.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": c.id,
            "title": c.title,
            "mode": c.mode,
            "created_at": c.created_at.isoformat(),
            "updated_at": c.updated_at.isoformat() if c.updated_at else c.created_at.isoformat(),
            "message_count": len(c.messages),
        }
        for c in convos
    ]


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a conversation with all messages."""
    convo = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id,
    ).first()
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return {
        "id": convo.id,
        "title": convo.title,
        "mode": convo.mode,
        "created_at": convo.created_at.isoformat(),
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "provider": m.provider,
                "provider_name": m.provider_name,
                "mode": m.mode,
                "metadata": json.loads(m.metadata_json) if m.metadata_json else None,
                "created_at": m.created_at.isoformat(),
            }
            for m in sorted(convo.messages, key=lambda x: x.created_at)
        ],
    }


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a conversation."""
    convo = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id,
    ).first()
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")

    db.query(ConversationMessage).filter(
        ConversationMessage.conversation_id == conversation_id
    ).delete()
    db.delete(convo)
    db.commit()
    return {"message": "Conversation deleted"}


@router.put("/conversations/{conversation_id}/title")
def update_conversation_title(
    conversation_id: int,
    title: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update a conversation's title."""
    convo = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id,
    ).first()
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")

    convo.title = title[:200]
    db.commit()
    return {"message": "Title updated", "title": convo.title}
