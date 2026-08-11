import re
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class IncomingMessage:
    event_id: str
    message_id: str
    chat_id: str
    chat_type: Literal["p2p", "group"]
    sender_open_id: str
    sender_is_bot: bool
    message_type: str
    text: str
    mentions_bot: bool


@dataclass(frozen=True)
class RoutedMessage:
    event_id: str
    reply_to_message_id: str
    session_id: str
    session_key: str
    prompt: str


def route_message(message: IncomingMessage) -> RoutedMessage | None:
    if message.sender_is_bot or message.message_type != "text":
        return None

    if message.chat_type == "group":
        if not message.mentions_bot:
            return None
        prompt = re.sub(r"^\s*@\S+\s*", "", message.text).strip()
        session_identity = f"feishu-group:{message.chat_id}"
    else:
        prompt = message.text.strip()
        session_identity = f"feishu-dm:{message.sender_open_id}"

    return RoutedMessage(
        event_id=message.event_id,
        reply_to_message_id=message.message_id,
        session_id=session_identity,
        session_key=session_identity,
        prompt=prompt,
    )
