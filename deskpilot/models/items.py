
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field, AwareDatetime


def current_time():
    return datetime.now(timezone.utc)


class ItemType(str, Enum):
    NOTE = "note"
    MESSAGE = "message"
    EVENT = "event"


class Route(str, Enum):
    NOTIFY_NOW = "notify_now"
    SUMMARIZE_LATER = "summarize_later"
    GENERATE_REPLY = "generate_reply"
    ASK_CLARIFICATION = "ask_clarification"
    SUGGEST_ACTION = "suggest_action"
    IGNORE = "ignore"


class Priority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class BaseItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: AwareDatetime = Field(default_factory=current_time)
    completed: bool = False


class Note(BaseItem):
    content: str = Field(min_length=1)
    deadline: AwareDatetime | None = None


class Message(BaseItem):
    sender: str
    subject: str
    content: str
    received_at: AwareDatetime = Field(default_factory=current_time)
    unread: bool = True


class Event(BaseItem):
    title: str
    description: str = ""
    start_time: AwareDatetime
    end_time: AwareDatetime | None = None


class Decision(BaseModel):
    item_id: str
    item_type: ItemType
    route: Route
    urgency: Priority
    importance: Priority
    confidence: float = Field(ge=0, le=1)
    reason: str
    missing_info: list[str] = Field(default_factory=list)
    summary: str | None = None
    notification: str | None = None
    reply_candidates: list[str] = Field(default_factory=list)
    actions: list[str] = Field(default_factory=list)
