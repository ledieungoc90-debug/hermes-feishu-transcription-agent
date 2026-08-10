from transcription_agent.events import IncomingMessage, route_message


def message(**overrides: object) -> IncomingMessage:
    values: dict[str, object] = {
        "event_id": "event-1",
        "message_id": "message-1",
        "chat_id": "chat-1",
        "chat_type": "p2p",
        "sender_open_id": "user-1",
        "sender_is_bot": False,
        "message_type": "text",
        "text": "hello",
        "mentions_bot": False,
    }
    values.update(overrides)
    return IncomingMessage(**values)  # type: ignore[arg-type]


def test_private_text_is_forwarded() -> None:
    routed = route_message(message())

    assert routed is not None
    assert routed.prompt == "hello"
    assert routed.session_id == "feishu-dm:user-1"
    assert routed.session_key == "feishu-dm:user-1"
    assert routed.reply_to_message_id == "message-1"


def test_group_text_without_bot_mention_is_ignored() -> None:
    assert route_message(message(chat_type="group")) is None


def test_group_text_with_bot_mention_is_cleaned_and_forwarded() -> None:
    routed = route_message(
        message(
            chat_type="group",
            mentions_bot=True,
            text="  @_user_1   summarize this  ",
        )
    )

    assert routed is not None
    assert routed.prompt == "summarize this"
    assert routed.session_id == "feishu-group:chat-1"
    assert routed.session_key == "feishu-group:chat-1"


def test_bot_authored_message_is_ignored() -> None:
    assert route_message(message(sender_is_bot=True)) is None


def test_non_text_message_is_ignored() -> None:
    assert route_message(message(message_type="file")) is None
