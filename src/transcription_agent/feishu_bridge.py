import json
import logging

import lark_oapi as lark
from lark_oapi.api.im.v1 import P2ImMessageReceiveV1

from .events import IncomingMessage, route_message
from .hermes_client import HermesClient
from .idempotency import EventStore


class FeishuBridge:
    def __init__(self, app_id: str, app_secret: str, hermes: HermesClient, store: EventStore):
        self._hermes = hermes
        self._store = store
        self._client = lark.Client.builder().app_id(app_id).app_secret(app_secret).build()

    def handle(self, event: P2ImMessageReceiveV1) -> None:
        header, body = event.header, event.event
        msg, sender = body.message, body.sender
        content = json.loads(msg.content or "{}")
        mentions = msg.mentions or []
        incoming = IncomingMessage(
            event_id=header.event_id,
            message_id=msg.message_id,
            chat_id=msg.chat_id,
            chat_type=msg.chat_type,
            sender_open_id=sender.sender_id.open_id,
            sender_is_bot=sender.sender_type == "app",
            message_type=msg.message_type,
            text=content.get("text", ""),
            mentions_bot=bool(mentions),
        )
        routed = route_message(incoming)
        if routed is None or not self._store.claim(routed.event_id):
            return
        logging.info("Processing Feishu event %s (%s)", routed.event_id, incoming.chat_type)
        answer = self._hermes.chat(routed.session_id, routed.session_key, routed.prompt)
        logging.info("Hermes completed event %s", routed.event_id)
        request = (lark.im.v1.ReplyMessageRequest.builder()
                   .message_id(routed.reply_to_message_id)
                   .request_body(lark.im.v1.ReplyMessageRequestBody.builder()
                                 .msg_type("text")
                                 .content(json.dumps({"text": answer}, ensure_ascii=False))
                                 .build()).build())
        response = self._client.im.v1.message.reply(request)
        if not response.success():
            logging.error("Feishu reply failed for event %s: %s %s", routed.event_id, response.code, response.msg)
            raise RuntimeError(f"Feishu reply failed: {response.code} {response.msg}")
        logging.info("Feishu reply completed event %s", routed.event_id)


def run_bridge(settings) -> None:
    bridge = FeishuBridge(
        settings.feishu_app_id,
        settings.feishu_app_secret.get_secret_value(),
        HermesClient(settings.hermes_api_url, settings.hermes_api_key.get_secret_value(), settings.hermes_model_id),
        EventStore(settings.bridge_db_path),
    )
    dispatcher = (lark.EventDispatcherHandler.builder("", "")
                  .register_p2_im_message_receive_v1(bridge.handle).build())
    logging.info("Starting Feishu long connection")
    lark.ws.Client(settings.feishu_app_id, settings.feishu_app_secret.get_secret_value(),
                   event_handler=dispatcher, log_level=lark.LogLevel.INFO).start()
